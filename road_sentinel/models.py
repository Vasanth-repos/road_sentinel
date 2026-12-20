from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator


class HazardType(StrEnum):
    stationary_vehicle_obstruction = "stationary_vehicle_obstruction"


class Direction(StrEnum):
    northbound = "northbound"
    southbound = "southbound"
    eastbound = "eastbound"
    westbound = "westbound"
    unknown = "unknown"


class Severity(StrEnum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class SourceHealth(StrEnum):
    healthy = "healthy"
    degraded = "degraded"
    unavailable = "unavailable"


class CoverageState(StrEnum):
    monitored = "monitored"
    limited = "limited_coverage"
    unknown = "unknown_coverage"
    unavailable = "source_unavailable"


class VerificationStatus(StrEnum):
    unverified = "unverified"
    verified = "verified"
    rejected = "rejected"


class HazardLifecycle(StrEnum):
    detected = "detected"
    pending_verification = "pending_verification"
    verified = "verified"
    active = "active"
    under_investigation = "under_investigation"
    resolved = "resolved"
    expired = "expired"
    rejected = "rejected"


class Observation(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    event_id: Annotated[str, Field(min_length=1, max_length=128)]
    hazard_type: HazardType
    segment_id: Annotated[str, Field(min_length=1, max_length=128)]
    source_id: Annotated[str, Field(min_length=1, max_length=128)]
    latitude: float
    longitude: float
    direction: Direction
    road_zone: Annotated[str, Field(min_length=1, max_length=128)]
    severity: Severity
    detection_confidence: Annotated[float, Field(ge=0, le=1)]
    evidence_summary: Annotated[str, Field(min_length=1, max_length=500)]
    observed_at: datetime
    verification_at: datetime | None = None
    expires_at: datetime
    source_health: SourceHealth
    coverage_status: CoverageState
    verification_status: VerificationStatus = VerificationStatus.unverified
    schema_version: Annotated[str, Field(pattern=r"^1\.0$")] = "1.0"

    @field_validator("observed_at", "verification_at", "expires_at")
    @classmethod
    def timezone_required(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("timestamps must include a timezone")
        return value


class AssuranceDecision(BaseModel):
    eligible_for_publication: bool
    decision_status: str
    reason_codes: list[str]
    explanation: str
    evaluated_at: datetime


class AuditEntry(BaseModel):
    action: str
    from_state: HazardLifecycle | None = None
    to_state: HazardLifecycle
    actor_role: str
    occurred_at: datetime


class HazardRecord(Observation):
    hazard_id: str
    lifecycle_status: HazardLifecycle
    assurance: AssuranceDecision
    audit_history: list[AuditEntry] = Field(default_factory=list)


class TransitionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reason: Annotated[str, Field(min_length=1, max_length=300)]


class CoverageRecord(BaseModel):
    source_id: str
    state: CoverageState
    source_health: SourceHealth
    updated_at: datetime


class SystemStatus(BaseModel):
    service: str
    status: str
    storage: str
    privacy_mode: str
    synthetic_data_only: bool


class RoadSegmentResponse(BaseModel):
    segment_id: str
    road_name: str | None
    permitted_direction: str
    verification_status: str


class RegionalAdvisoryResponse(BaseModel):
    advisory_id: str
    region_id: str
    hazard_id: str
    generated_at: datetime


class StaticAdvisoryResponse(BaseModel):
    advisory_id: str
    road_segment_id: str
    advisory_type: str
    applicable_direction: str
    verification_status: str
