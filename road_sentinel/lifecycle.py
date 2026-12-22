from __future__ import annotations

from datetime import datetime, timezone

from .models import AuditEntry, HazardLifecycle, HazardRecord

VALID_TRANSITIONS: dict[HazardLifecycle, set[HazardLifecycle]] = {
    HazardLifecycle.detected: {HazardLifecycle.pending_verification, HazardLifecycle.rejected},
    HazardLifecycle.pending_verification: {HazardLifecycle.verified, HazardLifecycle.rejected},
    HazardLifecycle.verified: {HazardLifecycle.active, HazardLifecycle.expired, HazardLifecycle.rejected},
    HazardLifecycle.active: {HazardLifecycle.under_investigation, HazardLifecycle.expired},
    HazardLifecycle.under_investigation: {HazardLifecycle.active, HazardLifecycle.resolved, HazardLifecycle.expired},
    HazardLifecycle.resolved: set(),
    HazardLifecycle.expired: set(),
    HazardLifecycle.rejected: set(),
}


def transition(hazard: HazardRecord, target: HazardLifecycle, *, action: str, actor_role: str, now: datetime | None = None) -> HazardRecord:
    if target not in VALID_TRANSITIONS[hazard.lifecycle_status]:
        raise ValueError(f"invalid lifecycle transition: {hazard.lifecycle_status} -> {target}")
    timestamp = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    history = [*hazard.audit_history, AuditEntry(action=action, from_state=hazard.lifecycle_status, to_state=target, actor_role=actor_role, occurred_at=timestamp)]
    return hazard.model_copy(update={"lifecycle_status": target, "audit_history": history})


def expire_if_needed(hazard: HazardRecord, now: datetime) -> HazardRecord:
    if hazard.expires_at <= now and hazard.lifecycle_status in {HazardLifecycle.detected, HazardLifecycle.pending_verification, HazardLifecycle.verified, HazardLifecycle.active, HazardLifecycle.under_investigation}:
        return transition(hazard, HazardLifecycle.expired, action="expiry", actor_role="system", now=now)
    return hazard
