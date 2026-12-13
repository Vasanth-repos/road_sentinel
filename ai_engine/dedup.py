from __future__ import annotations

from dataclasses import dataclass

from .privacy import RoadLevelObservation


@dataclass
class ObservationDeduplicator:
    window_seconds: int = 30

    def __post_init__(self) -> None:
        if self.window_seconds < 1:
            raise ValueError("window_seconds must be positive")
        self._seen: dict[tuple[str, str, str], float] = {}

    def accept(self, observation: RoadLevelObservation) -> bool:
        key = (observation.source_id, observation.segment_id, observation.hazard_type)
        timestamp = observation.observed_at.timestamp()
        prior = self._seen.get(key)
        if prior is not None and timestamp - prior < self.window_seconds:
            return False
        self._seen[key] = timestamp
        cutoff = timestamp - self.window_seconds
        self._seen = {item: value for item, value in self._seen.items() if value >= cutoff}
        return True

    def reset(self) -> None:
        self._seen.clear()

