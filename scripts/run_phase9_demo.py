from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import numpy as np
from fastapi.testclient import TestClient

from ai_engine.backend import to_backend_observation
from ai_engine.pipeline import HazardDetectionPipeline
from ai_engine.synthetic import default_calibration
from ai_engine.types import Detection, DetectionFrame
from ai_engine.video import assess_frame_quality
from app import create_app
from signboard.decision import SignboardDecisionEngine
from signboard.models import CalibrationStatus, Direction, Measurement, SensorQuality, SpeedLimit, TargetAttribution


def main() -> None:
    api = TestClient(create_app())
    source_headers = {"X-Source-Token": "local-synthetic-source"}
    admin_headers = {"X-Admin-Token": "local-synthetic-admin", "X-Role": "traffic_authority_operator"}
    maintenance_headers = {"X-Admin-Token": "local-synthetic-admin", "X-Role": "maintenance_coordinator"}
    base = datetime.now(timezone.utc).replace(microsecond=0)
    quality = assess_frame_quality(np.random.default_rng(99).integers(40, 220, (480, 640, 3), dtype=np.uint8))[0]
    pipeline = HazardDetectionPipeline(default_calibration(), "yolox_s-cpu", stationary_seconds=8)
    observations = []
    for seconds in range(0, 13, 2):
        frame = DetectionFrame((Detection(7, "truck", .95, 320, 390, 365, 435),), base + timedelta(seconds=seconds), "synthetic-yolox-input", 0.0)
        observations.extend(pipeline.process(frame, quality, latitude=13.0358, longitude=80.2447).observations)
    if not observations:
        raise RuntimeError("synthetic stationary obstruction did not produce a candidate")
    backend_observation = to_backend_observation(observations[0])
    ingested = api.post("/api/v1/observations", headers=source_headers, json=backend_observation.model_dump(mode="json"))
    ingested.raise_for_status()
    verified = api.post(f"/api/v1/hazards/{backend_observation.event_id}/verify", headers=admin_headers, json={"reason": "simulated authority review"})
    verified.raise_for_status()
    advisories_before_resolution = api.get("/api/v1/advisories").json()
    task = api.post("/api/v1/dashboard/tasks", headers=admin_headers, json={"hazard_id": backend_observation.event_id, "road_segment_id": backend_observation.segment_id, "category": "field_inspection", "priority": "high"})
    task_update = api.patch(f"/api/v1/dashboard/tasks/{task.json()['task_id']}", headers=maintenance_headers, json={"state": "awaiting_resolution_verification", "progress_note": "simulated corrective action completed", "resolution_evidence_summary": "synthetic evidence"})
    resolved = api.post(f"/api/v1/hazards/{backend_observation.event_id}/resolve", headers=admin_headers, json={"reason": "simulated authorized resolution verification"})
    advisories_after_resolution = api.get("/api/v1/advisories").json()
    for outcome in ("within_verified_speed_limit", "above_verified_speed_limit", "near_threshold_or_uncertain"):
        api.post("/api/v1/signboard/aggregates", headers=source_headers, json={"source_id": "synthetic-signboard-sensor", "outcome": outcome, "synthetic": True})
    speed_summary = api.get("/api/v1/dashboard/speed-analytics", headers={"X-Admin-Token": "local-synthetic-admin", "X-Role": "safety_analyst"})
    limit = SpeedLimit(segment_id="segment-anna-salai", direction=Direction.eastbound, speed_limit_kmh=50, source="synthetic verified authority record", valid_from=base - timedelta(minutes=1), valid_until=base + timedelta(hours=1))
    measurement = Measurement(measurement_id="local-only", source_id="synthetic-signboard-sensor", measured_speed_kmh=62, direction=Direction.eastbound, measured_at=base, uncertainty_kmh=2, sensor_quality=SensorQuality.healthy, calibration_status=CalibrationStatus.valid, target_attribution=TargetAttribution.single_reliable_approaching, target_count=1)
    signboard = SignboardDecisionEngine().decide(measurement, limit, expected_direction="eastbound", now=base)
    result = {"synthetic": True, "ai_to_backend": {"ingest_status": ingested.status_code, "verification_status": verified.status_code, "eligible": verified.json()["assurance"]["eligible_for_publication"]}, "closed_loop": {"advisories_before_resolution": len(advisories_before_resolution), "task_status": task_update.json()["state"], "resolution_status": resolved.status_code, "advisories_after_resolution": len(advisories_after_resolution)}, "speed_feedback": {"decision": signboard.mode, "message": signboard.message, "aggregate_status": speed_summary.status_code, "aggregate": speed_summary.json()}, "privacy": {"raw_frames_uploaded": False, "vehicle_identity_uploaded": False, "individual_speed_uploaded": False}}
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
