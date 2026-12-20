from __future__ import annotations

from datetime import datetime, timedelta, timezone

from .config import Settings
from .coverage import coverage_allows_publication
from .models import AssuranceDecision, HazardLifecycle, Observation, VerificationStatus
from .repository import HazardRepository


class SafetyAssuranceEngine:
    def __init__(self, settings: Settings, repository: HazardRepository, source_ids: set[str]) -> None:
        self.settings = settings
        self.repository = repository
        self.source_ids = source_ids

    def evaluate(self, observation: Observation, now: datetime, *, check_duplicate: bool = True) -> AssuranceDecision:
        current = now.astimezone(timezone.utc)
        reasons: list[str] = []
        if observation.source_id not in self.source_ids:
            reasons.append("SOURCE_NOT_AUTHORIZED")
        if observation.source_health != "healthy":
            reasons.append("SOURCE_NOT_HEALTHY")
        if len(observation.evidence_summary) < 10:
            reasons.append("EVIDENCE_INSUFFICIENT")
        if observation.detection_confidence < self.settings.minimum_confidence:
            reasons.append("CONFIDENCE_BELOW_THRESHOLD")
        if not (-90 <= observation.latitude <= 90 and -180 <= observation.longitude <= 180):
            reasons.append("GEOGRAPHY_INVALID")
        if observation.direction == "unknown":
            reasons.append("DIRECTION_UNKNOWN")
        if observation.expires_at <= observation.observed_at or observation.expires_at <= current:
            reasons.append("EVENT_EXPIRED_OR_INVALID")
        if observation.observed_at < current - timedelta(seconds=self.settings.maximum_observation_age_seconds):
            reasons.append("OBSERVATION_STALE")
        if observation.observed_at > current + timedelta(minutes=5):
            reasons.append("OBSERVATION_IN_FUTURE")
        if observation.expires_at > observation.observed_at + timedelta(seconds=self.settings.maximum_validity_seconds):
            reasons.append("VALIDITY_WINDOW_TOO_LONG")
        if observation.coverage_status != "monitored":
            reasons.append("COVERAGE_NOT_MONITORED")
        if observation.verification_status != VerificationStatus.verified:
            reasons.append("NOT_VERIFIED")
        if check_duplicate and self.repository.is_duplicate(observation.event_id):
            reasons.append("DUPLICATE_EVENT")
        eligible = not reasons and coverage_allows_publication(observation.coverage_status, observation.source_health)
        status = "eligible" if eligible else "suppressed"
        explanation = "Eligible only after all assurance gates pass." if eligible else "Suppressed; " + ", ".join(reasons)
        return AssuranceDecision(eligible_for_publication=eligible, decision_status=status, reason_codes=reasons, explanation=explanation, evaluated_at=current)
