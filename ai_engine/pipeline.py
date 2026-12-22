from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from .calibration import CalibrationConfig, validate_calibration, road_contact_point
from .motion import MotionEstimator
from .privacy import RoadLevelObservation, make_observation
from .reasoning import ObstructionCandidate, StationaryObstructionDetector
from .traffic import analyse_traffic
from .trackers import TemporaryTrack, TemporaryTracker
from .trackers.bytetrack import ByteTracker
from .temporal import CandidateState, ObstructionStateMachine
from .dedup import ObservationDeduplicator
from .types import Detection, DetectionFrame
from .video import FrameQuality, SourceHealth


@dataclass(frozen=True)
class PipelineResult:
    candidates: tuple[ObstructionCandidate, ...]
    observations: tuple[RoadLevelObservation, ...]
    traffic_state: str
    source_health: SourceHealth
    inference_ms: float
    tracks: tuple[TemporaryTrack, ...] = ()
    observation_scores: tuple[float, ...] = ()


class HazardDetectionPipeline:
    def __init__(self, calibration: CalibrationConfig, model_version: str, stationary_seconds: float = 8.0,
                 *, tracker: ByteTracker | None = None, minimum_confidence: float = 0.60):
        self.calibration = validate_calibration(calibration)
        self.model_version = model_version
        self.tracker = tracker or TemporaryTracker()
        self.previous_ids: set[int] = set()
        self.motion = MotionEstimator(stationary_seconds=stationary_seconds)
        self.reasoner = StationaryObstructionDetector(minimum_stationary_seconds=stationary_seconds,
                                                     minimum_confidence=minimum_confidence)
        self.temporal = ObstructionStateMachine(confirmation_samples=2)
        self.deduplicator = ObservationDeduplicator()

    def process(self, frame: DetectionFrame, quality: FrameQuality, *, latitude: float, longitude: float, expires_after_seconds: int = 30) -> PipelineResult:
        if quality.health in {SourceHealth.unavailable, SourceHealth.calibration_invalid}:
            return PipelineResult((), (), "source_unavailable", quality.health, frame.inference_ms)
        tracks = self.tracker.update(frame.detections)
        visible = {track.track_id for track in tracks}
        for missing in self.previous_ids - visible:
            self.motion.forget(missing)
            self.temporal.forget(missing)
        self.previous_ids = visible
        estimates = []
        for track in tracks:
            d = track.detection
            position = road_contact_point((d.x1, d.y1, d.x2, d.y2))
            tolerance = min(22.0, 0.10 * max(d.x2 - d.x1, d.y2 - d.y1))
            estimates.append((track, self.motion.update(track.track_id, position, frame.observed_at.timestamp(), tolerance_px=tolerance)))
            if not self.calibration.lane_for(position):
                self.motion.forget(track.track_id)
        traffic = analyse_traffic([estimate.state for _, estimate in estimates], len(tracks))
        candidates: list[ObstructionCandidate] = []
        observations: list[RoadLevelObservation] = []
        scores = []
        for track, estimate in estimates:
            candidate = self.reasoner.evaluate(track.detection, track.track_id, estimate, traffic, quality, self.calibration, frame.observed_at)
            candidates.append(candidate)
            temporal = self.temporal.update(candidate, frame.observed_at.timestamp())
            lane = self.calibration.lane_for(road_contact_point((track.detection.x1, track.detection.y1, track.detection.x2, track.detection.y2)))
            observation = make_observation(candidate, observation_id=f"{self.calibration.source_id}-{track.track_id}-{int(frame.observed_at.timestamp())}", source_id=self.calibration.source_id, segment_id=self.calibration.segment_id, latitude=latitude, longitude=longitude, direction=lane.direction if lane else "unknown", road_zone=lane.name if lane else "unknown", expires_at=frame.observed_at + timedelta(seconds=expires_after_seconds), source_health=quality, model_version=self.model_version) if temporal.current == CandidateState.pending_verification else None
            if observation and self.deduplicator.accept(observation):
                observations.append(observation)
                scores.append(track.detection.confidence)
        return PipelineResult(tuple(candidates), tuple(observations), traffic.state, quality.health, frame.inference_ms,
                              tuple(tracks), tuple(scores))

