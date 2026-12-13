from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from .calibration import CalibrationConfig, road_contact_point
from .motion import MotionEstimate, MotionState
from .traffic import TrafficContext
from .types import Detection
from .video import FrameQuality, SourceHealth


@dataclass(frozen=True)
class ObstructionCandidate:
    track_id: int
    classification: str
    evidence_quality: str
    uncertainty_score: float
    stationary_duration_seconds: float
    reason_codes: tuple[str, ...]
    explanation: str
    recommended_action: str
    evaluated_at: datetime


class StationaryObstructionDetector:
    def __init__(self, minimum_confidence: float = 0.60, minimum_stationary_seconds: float = 8.0):
        self.minimum_confidence = minimum_confidence
        self.minimum_stationary_seconds = minimum_stationary_seconds

    def evaluate(self, detection: Detection, track_id: int, motion: MotionEstimate, traffic: TrafficContext, quality: FrameQuality, calibration: CalibrationConfig, timestamp: datetime) -> ObstructionCandidate:
        reasons: list[str] = []
        contact = road_contact_point((detection.x1, detection.y1, detection.x2, detection.y2))
        lane = calibration.lane_for(contact)
        excluded = calibration.is_excluded(contact)
        if detection.confidence < self.minimum_confidence:
            reasons.append("DETECTION_CONFIDENCE_LOW")
        if motion.state == MotionState.uncertain:
            reasons.append("MOTION_UNCERTAIN")
        if motion.state not in {MotionState.temporarily_stopped, MotionState.persistently_stationary}:
            reasons.append("VEHICLE_NOT_STATIONARY")
        if motion.stationary_duration_seconds < self.minimum_stationary_seconds:
            reasons.append("INSUFFICIENT_STATIONARY_DURATION")
        if lane is None:
            reasons.append("NOT_IN_ACTIVE_LANE")
        if excluded:
            reasons.append("EXCLUDED_OR_LEGAL_STOP_ZONE")
        if quality.health != SourceHealth.healthy:
            reasons.append("SOURCE_DEGRADED")
        if traffic.state == "congestion":
            reasons.append("CONGESTION_CONTEXT")
        if reasons:
            classification = "legal_or_uncertain" if excluded or "CONGESTION_CONTEXT" in reasons else "continue_observation"
            action = "continue observation; do not publish"
            quality_label = "insufficient"
        else:
            classification = "potential_obstruction"
            action = "submit road-level observation for independent verification"
            quality_label = "sufficient_for_candidate"
        uncertainty = min(1.0, len(reasons) / 7.0)
        explanation = "Potential active-lane obstruction candidate." if not reasons else "Candidate suppressed: " + ", ".join(reasons)
        return ObstructionCandidate(track_id, classification, quality_label, uncertainty, motion.stationary_duration_seconds, tuple(reasons), explanation, action, timestamp.astimezone(timezone.utc))

