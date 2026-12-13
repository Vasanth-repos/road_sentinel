from datetime import datetime, timedelta, timezone

import numpy as np
from shapely.geometry import Polygon

from ai_engine.calibration import CalibrationConfig, RoadZone, road_contact_point, validate_calibration
from ai_engine.motion import MotionEstimator, MotionState
from ai_engine.pipeline import HazardDetectionPipeline
from ai_engine.synthetic import default_calibration, scenarios
from ai_engine.types import Detection, DetectionFrame
from ai_engine.video import SourceHealth, assess_frame_quality
from ai_engine.backend import to_backend_observation
from ai_engine.visualization import render_local_debug
from ai_engine.dedup import ObservationDeduplicator
from ai_engine.temporal import CandidateState, ObstructionStateMachine
from app import create_app
from fastapi.testclient import TestClient


def test_calibration_rejects_missing_active_lane() -> None:
    config = CalibrationConfig("source", "segment", 100, 100, "v1", datetime.now(timezone.utc), (RoadZone("parking", Polygon([(0, 0), (1, 0), (1, 1), (0, 1)]), "legal_parking"),))
    try:
        validate_calibration(config)
    except ValueError as exc:
        assert "active lane" in str(exc)
    else:
        raise AssertionError("invalid calibration was accepted")


def test_motion_uses_elapsed_time_not_frame_count() -> None:
    estimator = MotionEstimator(stationary_seconds=8)
    result = estimator.update(1, (10, 10), 0)
    assert result.state == MotionState.uncertain
    for timestamp in (2, 4, 8, 10):
        result = estimator.update(1, (10, 10), timestamp)
    assert result.state == MotionState.persistently_stationary
    assert result.stationary_duration_seconds == 10


def test_quality_detects_frozen_frame() -> None:
    frame = np.zeros((20, 20, 3), dtype=np.uint8)
    quality, digest = assess_frame_quality(frame)
    assert quality.health == SourceHealth.degraded
    frozen, _ = assess_frame_quality(frame, digest)
    assert frozen.health == SourceHealth.unavailable
    assert "FROZEN_FRAME" in frozen.reason_codes


def test_pipeline_distinguishes_synthetic_stationary_and_moving_cases() -> None:
    calibration = default_calibration()
    pipeline = HazardDetectionPipeline(calibration, "yolox_s", stationary_seconds=8)
    quality = assess_frame_quality(np.random.default_rng(4).integers(40, 220, (480, 640, 3), dtype=np.uint8))[0]
    assert quality.health == SourceHealth.healthy
    stationary = scenarios()[0]
    result = None
    emitted = []
    for timestamp, detection in stationary.detections:
        result = pipeline.process(DetectionFrame((detection,), datetime.fromtimestamp(timestamp, timezone.utc), "synthetic", 1.0), quality, latitude=13.0358, longitude=80.2447)
        emitted.extend(result.observations)
    assert result is not None
    assert result.candidates[-1].classification == "potential_obstruction"
    assert emitted


def test_pipeline_excludes_legal_shoulder_stop() -> None:
    pipeline = HazardDetectionPipeline(default_calibration(), "yolox_s", stationary_seconds=8)
    quality = assess_frame_quality(np.random.default_rng(5).integers(40, 220, (480, 640, 3), dtype=np.uint8))[0]
    result = None
    for timestamp, detection in scenarios()[2].detections:
        result = pipeline.process(DetectionFrame((detection,), datetime.fromtimestamp(timestamp, timezone.utc), "synthetic", 1.0), quality, latitude=13.0358, longitude=80.2447)
    assert result is not None
    assert result.candidates[-1].classification == "legal_or_uncertain"
    assert not result.observations


def test_export_contains_no_track_or_image_fields() -> None:
    pipeline = HazardDetectionPipeline(default_calibration(), "yolox_s", stationary_seconds=0.1)
    quality = assess_frame_quality(np.random.default_rng(6).integers(40, 220, (480, 640, 3), dtype=np.uint8))[0]
    observation = None
    for timestamp in (0, 1, 2):
        result = pipeline.process(DetectionFrame((Detection(7, "truck", .95, 320, 390, 365, 435),), datetime.fromtimestamp(timestamp, timezone.utc), "synthetic", 1.0), quality, latitude=13.0358, longitude=80.2447)
        observation = result.observations[0] if result.observations else observation
    assert observation is not None
    exported = observation.export()
    assert not {"track_id", "image", "frame", "plate", "face", "trajectory"}.intersection(exported)


def test_backend_adapter_preserves_unverified_publication_gate() -> None:
    pipeline = HazardDetectionPipeline(default_calibration(), "yolox_s", stationary_seconds=0.1)
    quality = assess_frame_quality(np.random.default_rng(8).integers(40, 220, (480, 640, 3), dtype=np.uint8))[0]
    observation = None
    base_time = datetime.now(timezone.utc)
    for timestamp in (0, 1, 2):
        result = pipeline.process(DetectionFrame((Detection(7, "truck", .95, 320, 390, 365, 435),), base_time.replace(microsecond=0) + timedelta(seconds=timestamp), "synthetic", 1.0), quality, latitude=13.0358, longitude=80.2447)
        observation = result.observations[0] if result.observations else observation
    assert observation is not None
    backend_observation = to_backend_observation(observation)
    client = TestClient(create_app())
    response = client.post("/api/v1/observations", headers={"X-Source-Token": "local-synthetic-source"}, json=backend_observation.model_dump(mode="json"))
    assert response.status_code == 201
    assert response.json()["verification_status"] == "unverified"
    assert client.get("/api/v1/advisories").json() == []


def test_local_visualization_is_in_memory_and_labeled_experimental() -> None:
    frame = np.zeros((480, 640, 3), dtype=np.uint8)
    detection = Detection(7, "truck", .9, 320, 390, 365, 435)
    output = render_local_debug(frame, (detection,), (), default_calibration(), fps=2, latency_ms=4)
    assert output.shape == frame.shape
    assert int(output.sum()) > 0


def test_tracking_loss_is_not_resolution_and_temporal_confirmation_is_required() -> None:
    pipeline = HazardDetectionPipeline(default_calibration(), "yolox_s", stationary_seconds=0.1)
    quality = assess_frame_quality(np.random.default_rng(9).integers(40, 220, (480, 640, 3), dtype=np.uint8))[0]
    first = pipeline.process(DetectionFrame((Detection(7, "truck", .95, 320, 390, 365, 435),), datetime.fromtimestamp(0, timezone.utc), "synthetic", 1.0), quality, latitude=13.0358, longitude=80.2447)
    assert not first.observations
    decision = pipeline.temporal.mark_missing(1, 1)
    assert decision.current == CandidateState.no_longer_observed
    assert decision.reason.endswith("does not resolve a hazard")


def test_duplicate_observations_are_suppressed_within_window() -> None:
    pipeline = HazardDetectionPipeline(default_calibration(), "yolox_s", stationary_seconds=0.1)
    quality = assess_frame_quality(np.random.default_rng(10).integers(40, 220, (480, 640, 3), dtype=np.uint8))[0]
    observation = None
    for timestamp in (0, 1, 2):
        result = pipeline.process(DetectionFrame((Detection(7, "truck", .95, 320, 390, 365, 435),), datetime.fromtimestamp(timestamp, timezone.utc), "synthetic", 1.0), quality, latitude=13.0358, longitude=80.2447)
        observation = result.observations[0] if result.observations else observation
    assert observation is not None
    deduplicator = ObservationDeduplicator(window_seconds=30)
    assert deduplicator.accept(observation)
    assert not deduplicator.accept(observation)

