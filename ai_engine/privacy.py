from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime

from .reasoning import ObstructionCandidate
from .video import FrameQuality


@dataclass(frozen=True)
class RoadLevelObservation:
    observation_id: str
    source_id: str
    segment_id: str
    hazard_type: str
    latitude: float
    longitude: float
    direction: str
    road_zone: str
    stationary_duration_seconds: float
    evidence_quality: str
    uncertainty_score: float
    evidence_summary: str
    observed_at: datetime
    expires_at: datetime
    source_health: str
    calibration_status: str
    model_version: str
    reasoning_policy_version: str
    synthetic: bool = True

    def export(self) -> dict[str, object]:
        return asdict(self)


def make_observation(candidate: ObstructionCandidate, *, observation_id: str, source_id: str, segment_id: str, latitude: float, longitude: float, direction: str, road_zone: str, expires_at: datetime, source_health: FrameQuality, model_version: str, synthetic: bool = True) -> RoadLevelObservation | None:
    if candidate.classification != "potential_obstruction":
        return None
    return RoadLevelObservation(observation_id, source_id, segment_id, "stationary_vehicle_obstruction", latitude, longitude, direction, road_zone, candidate.stationary_duration_seconds, candidate.evidence_quality, candidate.uncertainty_score, candidate.explanation, candidate.evaluated_at, expires_at, source_health.health.value, "valid", model_version, "phase5-rule-v1", synthetic)

