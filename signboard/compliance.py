from __future__ import annotations

from datetime import datetime, timezone

from .models import ComplianceOutcome, Measurement, SpeedLimit


def evaluate_measurement(measurement: Measurement, speed_limit: SpeedLimit | None, *, expected_direction: str | None = None, now: datetime | None = None, freshness_seconds: int = 10) -> tuple[ComplianceOutcome, list[str]]:
    current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    if measurement.sensor_quality.value != "healthy":
        return ComplianceOutcome.measurement_unavailable, ["SENSOR_NOT_HEALTHY"]
    if measurement.calibration_status.value != "valid":
        return ComplianceOutcome.calibration_invalid, ["CALIBRATION_INVALID"]
    if measurement.measured_at > current:
        return ComplianceOutcome.measurement_unavailable, ["MEASUREMENT_IN_FUTURE"]
    if (current - measurement.measured_at).total_seconds() >= freshness_seconds:
        return ComplianceOutcome.measurement_unavailable, ["MEASUREMENT_STALE"]
    if speed_limit is None or speed_limit.verification_status != "verified" or not (speed_limit.valid_from <= current < speed_limit.valid_until):
        return ComplianceOutcome.limit_unavailable, ["VERIFIED_SPEED_LIMIT_UNAVAILABLE"]
    if (measurement.direction.value == "unknown" or measurement.direction != speed_limit.direction
            or (expected_direction and measurement.direction.value != expected_direction)):
        return ComplianceOutcome.direction_mismatch, ["DIRECTION_MISMATCH"]
    if measurement.unit != "km/h":
        return ComplianceOutcome.measurement_unavailable, ["INVALID_UNIT"]
    if speed_limit.vehicle_category or not speed_limit.speed_limit_kmh.is_integer():
        return ComplianceOutcome.limit_unavailable, ["LIMIT_NOT_APPLICABLE"]
    if measurement.target_attribution.value != "single_reliable_approaching" or measurement.target_count != 1:
        return ComplianceOutcome.target_uncertain, ["TARGET_ATTRIBUTION_UNCERTAIN"]
    lower = measurement.measured_speed_kmh - measurement.uncertainty_kmh
    upper = measurement.measured_speed_kmh + measurement.uncertainty_kmh
    if upper <= speed_limit.speed_limit_kmh:
        return ComplianceOutcome.within_limit, ["MEASUREMENT_INTERVAL_WITHIN_LIMIT"]
    if lower > speed_limit.speed_limit_kmh:
        return ComplianceOutcome.above_limit, ["MEASUREMENT_INTERVAL_ABOVE_LIMIT"]
    return ComplianceOutcome.uncertain, ["MEASUREMENT_OVERLAPS_LIMIT_THRESHOLD"]
