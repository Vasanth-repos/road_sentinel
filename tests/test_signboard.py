from datetime import datetime, timedelta, timezone

from signboard.compliance import evaluate_measurement
from signboard.controller import DisplayController
from signboard.decision import SignboardDecisionEngine
from signboard.models import CalibrationStatus, Direction, Measurement, SensorQuality, SpeedLimit, TargetAttribution, ComplianceOutcome
from signboard.simulator import SimulatorConfig, TrafficSimulator


NOW = datetime(2026, 12, 13, tzinfo=timezone.utc)


def limit(value: float = 50) -> SpeedLimit:
    return SpeedLimit(segment_id="segment-1", direction=Direction.eastbound, speed_limit_kmh=value, source="synthetic-authority-record", valid_from=NOW - timedelta(hours=1), valid_until=NOW + timedelta(hours=1))


def measurement(speed: float, uncertainty: float = 2, targets: int = 1) -> Measurement:
    return Measurement(measurement_id="local-1", source_id="synthetic-sensor", measured_speed_kmh=speed, direction=Direction.eastbound, measured_at=NOW, uncertainty_kmh=uncertainty, sensor_quality=SensorQuality.healthy, calibration_status=CalibrationStatus.valid, target_attribution=TargetAttribution.single_reliable_approaching if targets == 1 else TargetAttribution.multiple_targets, target_count=targets)


def test_uncertainty_prevents_noisy_overspeed_claim() -> None:
    outcome, reasons = evaluate_measurement(measurement(51, uncertainty=3), limit(), expected_direction="eastbound", now=NOW)
    assert outcome == ComplianceOutcome.uncertain
    assert "MEASUREMENT_OVERLAPS_LIMIT_THRESHOLD" in reasons


def test_reliable_overspeed_uses_approved_warning() -> None:
    message = SignboardDecisionEngine().decide(measurement(60, uncertainty=1), limit(), expected_direction="eastbound", now=NOW)
    assert message.mode == "warning"
    assert message.message == "SLOW DOWN"
    assert message.synthetic


def test_multiple_targets_get_generic_reminder() -> None:
    message = SignboardDecisionEngine().decide(measurement(60, targets=2), limit(), expected_direction="eastbound", now=NOW)
    assert message.mode == "generic_reminder"
    assert message.message == "SPEED LIMIT 50"
    assert message.measured_speed_kmh is None


def test_stale_measurement_cannot_keep_previous_speed() -> None:
    stale = measurement(72).model_copy(update={"measured_at": NOW - timedelta(seconds=20)})
    message = SignboardDecisionEngine().decide(stale, limit(), expected_direction="eastbound", now=NOW)
    assert message.mode == "blank"
    assert message.message == ""


def test_unknown_limit_is_blank_and_controller_has_safe_state() -> None:
    message = SignboardDecisionEngine().decide(measurement(60), None, expected_direction="eastbound", now=NOW)
    assert message.mode == "blank"
    controller = DisplayController()
    assert controller.apply(message, NOW)
    assert controller.safe_state(NOW).message == ""


def test_simulator_is_reproducible_and_synthetic() -> None:
    first = TrafficSimulator(SimulatorConfig(seed=4)).measurements(3, NOW)
    second = TrafficSimulator(SimulatorConfig(seed=4)).measurements(3, NOW)
    assert [item.measured_speed_kmh for item in first] == [item.measured_speed_kmh for item in second]
    assert all(item.synthetic for item in first)

