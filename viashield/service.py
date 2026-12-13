from __future__ import annotations

from datetime import datetime, timezone

from .assurance import SafetyAssuranceEngine
from .lifecycle import expire_if_needed, transition
from .models import HazardLifecycle, HazardRecord, Observation, TransitionRequest, VerificationStatus
from .repository import HazardRepository


class HazardService:
    def __init__(self, repository: HazardRepository, assurance: SafetyAssuranceEngine, clock) -> None:
        self.repository = repository
        self.assurance = assurance
        self.clock = clock

    def ingest(self, observation: Observation) -> HazardRecord:
        now = self.clock.now().astimezone(timezone.utc)
        decision = self.assurance.evaluate(observation, now)
        initial = HazardLifecycle.verified if observation.verification_status == "verified" else HazardLifecycle.pending_verification
        if observation.verification_status == "rejected":
            initial = HazardLifecycle.rejected
        hazard = HazardRecord(**observation.model_dump(), hazard_id=observation.event_id, lifecycle_status=initial, assurance=decision)
        return self.repository.add(hazard)

    def get(self, hazard_id: str) -> HazardRecord | None:
        hazard = self.repository.get(hazard_id)
        if hazard is None:
            return None
        current = expire_if_needed(hazard, self.clock.now().astimezone(timezone.utc))
        if current != hazard:
            self.repository.update(current)
        return current

    def list_hazards(self) -> list[HazardRecord]:
        return [self.get(hazard.hazard_id) for hazard in self.repository.list()]

    def advisories(self) -> list[HazardRecord]:
        return [hazard for hazard in self.list_hazards() if hazard and hazard.assurance.eligible_for_publication and hazard.lifecycle_status in {HazardLifecycle.verified, HazardLifecycle.active}]

    def verify(self, hazard_id: str, request: TransitionRequest, actor_role: str) -> HazardRecord:
        hazard = self.get(hazard_id)
        if hazard is None:
            raise KeyError(hazard_id)
        if hazard.lifecycle_status == HazardLifecycle.detected:
            hazard = transition(hazard, HazardLifecycle.pending_verification, action=request.reason, actor_role=actor_role, now=self.clock.now())
        hazard = transition(hazard, HazardLifecycle.verified, action=request.reason, actor_role=actor_role, now=self.clock.now())
        verified_at = self.clock.now()
        verified_hazard = hazard.model_copy(update={"verification_status": VerificationStatus.verified, "verification_at": verified_at})
        decision = self.assurance.evaluate(verified_hazard, verified_at, check_duplicate=False)
        return self.repository.update(verified_hazard.model_copy(update={"assurance": decision}))

    def resolve(self, hazard_id: str, request: TransitionRequest, actor_role: str) -> HazardRecord:
        hazard = self.get(hazard_id)
        if hazard is None:
            raise KeyError(hazard_id)
        if hazard.lifecycle_status == HazardLifecycle.verified:
            hazard = transition(hazard, HazardLifecycle.active, action="activate", actor_role=actor_role, now=self.clock.now())
        if hazard.lifecycle_status == HazardLifecycle.active:
            hazard = transition(hazard, HazardLifecycle.under_investigation, action="investigation", actor_role=actor_role, now=self.clock.now())
        if hazard.lifecycle_status != HazardLifecycle.under_investigation:
            raise ValueError("hazard must be active or under investigation before resolution")
        return self.repository.update(transition(hazard, HazardLifecycle.resolved, action=request.reason, actor_role=actor_role, now=self.clock.now()))
