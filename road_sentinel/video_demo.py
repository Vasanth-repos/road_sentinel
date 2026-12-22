from dataclasses import replace
from datetime import timedelta
from pathlib import Path
from threading import Lock
from uuid import UUID, uuid4

from fastapi import Body, Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from .assurance import SafetyAssuranceEngine
from .models import TransitionRequest
from .repository import InMemoryHazardRepository
from .service import HazardService


class Lane(BaseModel):
    model_config = ConfigDict(extra="forbid")
    points: list[tuple[int, int]] = Field(min_length=4, max_length=12)
    samples_per_second: int = Field(default=1, ge=1, le=3)


class VideoDemo:
    def __init__(self, settings, clock, control):
        self.settings = settings
        self.clock = clock
        self.control = control
        self.lock = Lock()
        self.detector = None
        self.session = None
        self.event = None

    def start(self, lane):
        from shapely.geometry import Polygon
        from ai_engine.calibration import CalibrationConfig, RoadZone
        from ai_engine.detectors.yolox_onnx import YoloXOnnxDetector
        from ai_engine.pipeline import HazardDetectionPipeline
        from ai_engine.trackers.bytetrack import ByteTracker

        polygon = Polygon(lane.points)
        if (not polygon.is_valid or polygon.area < 1000 or
                any(not (0 <= x <= 640 and 0 <= y <= 480) for x, y in lane.points)):
            raise HTTPException(422, "Mark the lane corners in perimeter order")
        if self.detector is None:
            model = Path(__file__).resolve().parents[1] / "models" / "yolox_s.onnx"
            if not model.is_file():
                raise HTTPException(503, "Local YOLOX-S model unavailable")
            self.detector = YoloXOnnxDetector(model, confidence_threshold=0.10, raw_bgr=True, intra_op_num_threads=2)
        self.started = self.clock.now()
        calibration = CalibrationConfig("synthetic-camera-1", "segment-anna-salai", 640, 480,
                                        "sample-v1", self.started, (RoadZone("eastbound-lane", polygon, "active_lane", "eastbound"),))
        self.rate = lane.samples_per_second
        self.pipeline = HazardDetectionPipeline(calibration, self.detector.model_name,
                                                tracker=ByteTracker(
                                                    track_thresh=0.25,
                                                    new_track_thresh=0.25,
                                                    low_thresh=0.10,
                                                    match_thresh=0.85,
                                                    low_match_thresh=0.80,
                                                    track_buffer=max(self.rate * 3, 6),
                                                    min_hits=1,
                                                ),
                                                minimum_confidence=self.settings.minimum_confidence)
        repo = InMemoryHazardRepository()
        self.service = HazardService(repo, SafetyAssuranceEngine(self.settings, repo, {calibration.source_id}), self.clock)
        self.session = uuid4()
        self.event = None
        self.previous = None
        self.next_frame = 0
        return {"session": self.session, "model": self.detector.model_name}

    def frame(self, session, index, data):
        import cv2
        import numpy as np
        from ai_engine.backend import to_backend_observation
        from ai_engine.video import SourceHealth, assess_frame_quality

        if (session != self.session or index != self.next_frame or
                not 0 <= index < 60 * self.rate or self.clock.now() >= self.started + timedelta(minutes=5)):
            raise HTTPException(409, "Replay stopped or out of sequence")
        header = data.find(b"\xff\xc0")
        if (len(data) > self.settings.max_request_bytes or not data.startswith(b"\xff\xd8") or
                header < 0 or data[header+5:header+9] != b"\x01\xe0\x02\x80"):
            raise HTTPException(422, "Expected a 640 x 480 baseline JPEG")
        image = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR)
        if image is None or image.shape != (480, 640, 3):
            raise HTTPException(422, "Invalid sample frame")
        quality, self.previous = assess_frame_quality(image, self.previous)
        if quality.health != SourceHealth.healthy:
            self.session = None
            self.pipeline = None
            raise HTTPException(422, "Sample quality failed: " + ", ".join(quality.reason_codes))
        second = index / self.rate
        frame = self.detector.detect(image, self.started + timedelta(seconds=second))
        vehicles = tuple(d for d in frame.detections if d.class_name in {"truck", "bus", "car", "motorcycle", "bicycle"})
        result = self.pipeline.process(replace(frame, detections=vehicles), quality, latitude=13.0358, longitude=80.2447)
        self.next_frame += 1
        if result.observations and not self.event:
            now = self.clock.now()
            evidence = replace(result.observations[0], observation_id=f"demo-{session}",
                               observed_at=now, expires_at=now + timedelta(minutes=2))
            observation = to_backend_observation(evidence, detection_confidence=result.observation_scores[0])
            self.event = self.service.ingest(observation).hazard_id
        if self.next_frame == 60 * self.rate:
            self.pipeline = None
        boxes = []
        for track, candidate in zip(result.tracks, result.candidates, strict=True):
            d = track.detection
            reasons = candidate.reason_codes
            state = "candidate" if candidate.classification == "potential_obstruction" else "tracking"
            if "DETECTION_CONFIDENCE_LOW" in reasons or "MOTION_UNCERTAIN" in reasons:
                state = "uncertain"
            elif "VEHICLE_NOT_STATIONARY" in reasons:
                state = "moving"
            elif state != "candidate":
                state = "stopped"
            duration = candidate.stationary_duration_seconds if state in {"stopped", "candidate"} else 0
            boxes.append({"kind": d.class_name, "state": state, "seconds": round(duration, 1),
                          "box": [round(v) for v in (d.x1, d.y1, d.x2, d.y2)]})
        return {"second": round(second, 1), "vehicles": len(boxes), "boxes": boxes, "traffic": result.traffic_state,
                "stationary": max((b["seconds"] for b in boxes), default=0),
                "pending": bool(self.event)}

    def alert(self):
        if self.event and self.control.advisory_allowed("synthetic-camera-1", "segment-anna-salai"):
            for hazard in self.service.advisories():
                if hazard.hazard_id == self.event and hazard.expires_at > self.clock.now():
                    return {"demo": True, "event": self.event, "expires": int(hazard.expires_at.timestamp()),
                            "segment": hazard.segment_id, "direction": "eastbound"}
        return {"demo": True, "event": None}


def register_video_demo(app, admin, settings, clock, control):
    demo = VideoDemo(settings, clock, control)
    prefix = "/api/v1/video-demo"

    def local(request: Request):
        if not request.client or request.client.host not in {"127.0.0.1", "::1", "testclient"}:
            raise HTTPException(403, "Local demo only")

    def operator(role: str = Depends(admin), _=Depends(local)):
        if role not in {"system_administrator", "traffic_authority_operator"}:
            raise HTTPException(403, "Operator required")

    @app.post(prefix, dependencies=[Depends(operator)])
    def start(lane: Lane):
        with demo.lock:
            return demo.start(lane)

    @app.post(prefix + "/{session}/frames/{second}", dependencies=[Depends(operator)])
    def frame(session: UUID, second: int, data: bytes = Body(media_type="image/jpeg")):
        with demo.lock:
            return demo.frame(session, second, data)

    @app.post(prefix + "/{session}/{action}", dependencies=[Depends(operator)])
    def review(session: UUID, action: str, role: str = Depends(admin)):
        with demo.lock:
            if session != demo.session:
                raise HTTPException(409, "Demo session no longer current")
            if action == "stop":
                demo.session = demo.event = None
                demo.pipeline = None
                return demo.alert()
            if action != "verify" or not demo.event:
                raise HTTPException(409, "No candidate to review")
            demo.service.verify(demo.event, TransitionRequest(reason="Operator reviewed synthetic video demo"), role)
            return demo.alert()

    @app.get(prefix + "/alert", dependencies=[Depends(local)])
    def alert(response: Response):
        response.headers["Cache-Control"] = "no-store"
        with demo.lock:
            return demo.alert()
