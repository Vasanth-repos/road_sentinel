from __future__ import annotations

from datetime import datetime, timezone
from enum import StrEnum
from pydantic import BaseModel, ConfigDict, Field, field_validator


class Direction(StrEnum):
    eastbound = "eastbound"
    westbound = "westbound"
    northbound = "northbound"
    southbound = "southbound"
    unknown = "unknown"


class SensorQuality(StrEnum):
    healthy = "healthy"
    degraded = "degraded"
    unavailable = "unavailable"


class CalibrationStatus(StrEnum):
    valid = "valid"
    invalid = "invalid"
    expired = "expired"


class TargetAttribution(StrEnum):
    single_reliable_approaching = "single_reliable_approaching"
    multiple_targets = "multiple_targets"
    ambiguous = "ambiguous"
    opposite_direction = "opposite_direction"
    no_longer_relevant = "no_longer_relevant"
    insufficient_evidence = "insufficient_evidence"


class ComplianceOutcome(StrEnum):
    within_limit = "within_verified_speed_limit"
    above_limit = "above_verified_speed_limit"
    uncertain = "near_threshold_or_uncertain"
    limit_unavailable = "speed_limit_unavailable"
    measurement_unavailable = "measurement_unavailable"
    target_uncertain = "target_attribution_uncertain"
    direction_mismatch = "direction_mismatch"
    calibration_invalid = "calibration_invalid"


class Measurement(BaseModel):
    model_config = ConfigDict(extra="forbid")
    measurement_id: str = Field(min_length=1, max_length=64)
    source_id: str = Field(min_length=1, max_length=128)
    measured_speed_kmh: float = Field(ge=0, le=300)
    unit: str = "km/h"
    direction: Direction
    measured_at: datetime
    uncertainty_kmh: float = Field(ge=0, le=100)
    sensor_quality: SensorQuality
    calibration_status: CalibrationStatus
    target_attribution: TargetAttribution
    target_count: int = Field(ge=0, le=100)
    synthetic: bool = True

    @field_validator("measured_at")
    @classmethod
    def timezone_required(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("measured_at must include a timezone")
        return value.astimezone(timezone.utc)


class SpeedLimit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    segment_id: str = Field(min_length=1, max_length=128)
    direction: Direction
    speed_limit_kmh: float = Field(gt=0, le=200)
    source: str = Field(min_length=1, max_length=200)
    verification_status: str = "verified"
    valid_from: datetime
    valid_until: datetime
    vehicle_category: str | None = None

    @field_validator("valid_from", "valid_until")
    @classmethod
    def limit_timezone(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("speed-limit timestamps must include a timezone")
        return value.astimezone(timezone.utc)


class SignboardMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: str
    message: str
    measured_speed_kmh: int | None = None
    speed_limit_kmh: int | None = None
    outcome: ComplianceOutcome
    reason_codes: list[str]
    valid_until: datetime
    synthetic: bool = True
