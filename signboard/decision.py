from __future__ import annotations

from datetime import datetime, timedelta, timezone

from .compliance import evaluate_measurement
from .models import ComplianceOutcome, Measurement, SignboardMessage, SpeedLimit


APPROVED_MESSAGES = {"SLOW DOWN", "SPEED LIMIT", "DRIVE SAFELY", ""}


class SignboardDecisionEngine:
    def __init__(self, *, max_display_seconds: int = 8, minimum_display_seconds: int = 2, freshness_seconds: int = 10):
        if not 1 <= minimum_display_seconds <= max_display_seconds:
            raise ValueError("invalid display timing")
        self.max_display_seconds = max_display_seconds
        self.minimum_display_seconds = minimum_display_seconds
        self.freshness_seconds = freshness_seconds
        self._last_message: SignboardMessage | None = None

    def decide(self, measurement: Measurement | None, speed_limit: SpeedLimit | None, *, expected_direction: str | None = None, sensor_available: bool = True, controller_available: bool = True, now: datetime | None = None) -> SignboardMessage:
        current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
        if not controller_available:
            return self._message("blank", "", ComplianceOutcome.measurement_unavailable, ["CONTROLLER_UNAVAILABLE"], current)
        if measurement is None or not sensor_available:
            if (speed_limit and speed_limit.verification_status == "verified"
                    and speed_limit.valid_from <= current < speed_limit.valid_until
                    and expected_direction and speed_limit.direction.value == expected_direction != "unknown"
                    and not speed_limit.vehicle_category and speed_limit.speed_limit_kmh.is_integer()):
                return self._message("static_fallback", f"SPEED LIMIT {int(speed_limit.speed_limit_kmh)}", ComplianceOutcome.measurement_unavailable, ["MEASUREMENT_UNAVAILABLE"], current, speed_limit=speed_limit)
            return self._message("blank", "", ComplianceOutcome.measurement_unavailable, ["MEASUREMENT_UNAVAILABLE", "NO_VERIFIED_LIMIT"], current)
        outcome, reasons = evaluate_measurement(measurement, speed_limit, expected_direction=expected_direction, now=current, freshness_seconds=self.freshness_seconds)
        if outcome == ComplianceOutcome.within_limit and speed_limit:
            return self._message("individual_feedback", f"{int(round(measurement.measured_speed_kmh))}  |  LIMIT {int(speed_limit.speed_limit_kmh)}", outcome, reasons, current, measurement, speed_limit)
        if outcome == ComplianceOutcome.above_limit and speed_limit:
            return self._message("warning", "SLOW DOWN", outcome, reasons, current, measurement, speed_limit)
        if outcome == ComplianceOutcome.limit_unavailable:
            return self._message("blank", "", outcome, reasons, current)
        if outcome == ComplianceOutcome.target_uncertain and speed_limit:
            return self._message("generic_reminder", f"SPEED LIMIT {int(speed_limit.speed_limit_kmh)}", outcome, reasons, current, measurement, speed_limit)
        return self._message("blank", "", outcome, reasons, current)

    def _message(self, mode: str, text: str, outcome: ComplianceOutcome, reasons: list[str], now: datetime, measurement: Measurement | None = None, speed_limit: SpeedLimit | None = None) -> SignboardMessage:
        if text not in {"", "SLOW DOWN"} and not text.startswith("SPEED LIMIT") and not (text.split("  |  ")[0].isdigit() if "  |  " in text else False):
            text = ""
            mode = "blank"
            reasons = [*reasons, "MESSAGE_NOT_ALLOWLISTED"]
        message = SignboardMessage(mode=mode, message=text, measured_speed_kmh=int(round(measurement.measured_speed_kmh)) if measurement and mode == "individual_feedback" else None, speed_limit_kmh=int(speed_limit.speed_limit_kmh) if speed_limit and mode != "blank" else None, outcome=outcome, reason_codes=reasons, valid_until=now + timedelta(seconds=self.max_display_seconds), synthetic=measurement.synthetic if measurement else True)
        if speed_limit:
            message.valid_until = min(message.valid_until, speed_limit.valid_until)
        if measurement:
            message.valid_until = min(message.valid_until, measurement.measured_at + timedelta(seconds=self.freshness_seconds))
        self._last_message = message
        return message
