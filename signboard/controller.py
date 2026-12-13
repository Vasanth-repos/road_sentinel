from __future__ import annotations

from datetime import datetime, timezone

from .models import SignboardMessage


class DisplayController:
    """Hardware-neutral local controller; no network or remote command endpoint."""

    def __init__(self, heartbeat_timeout_seconds: int = 15):
        self.heartbeat_timeout_seconds = heartbeat_timeout_seconds
        self.last_heartbeat: datetime | None = None
        self.current: SignboardMessage | None = None

    def heartbeat(self, now: datetime | None = None) -> None:
        self.last_heartbeat = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)

    def apply(self, message: SignboardMessage, now: datetime | None = None) -> bool:
        current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
        if message.valid_until <= current:
            self.current = None
            return False
        self.current = message
        return True

    def safe_state(self, now: datetime | None = None) -> SignboardMessage:
        current = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
        return SignboardMessage(mode="blank", message="", outcome="measurement_unavailable", reason_codes=["WATCHDOG_SAFE_STATE"], valid_until=current, synthetic=True)
