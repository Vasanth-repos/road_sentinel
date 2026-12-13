from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EventMetrics:
    true_positive: int
    false_positive: int
    false_negative: int

    @property
    def precision(self) -> float:
        denominator = self.true_positive + self.false_positive
        return self.true_positive / denominator if denominator else 0.0

    @property
    def recall(self) -> float:
        denominator = self.true_positive + self.false_negative
        return self.true_positive / denominator if denominator else 0.0

    @property
    def f1(self) -> float:
        total = self.precision + self.recall
        return 2 * self.precision * self.recall / total if total else 0.0


def event_metrics(true_positive: int, false_positive: int, false_negative: int) -> EventMetrics:
    if min(true_positive, false_positive, false_negative) < 0:
        raise ValueError("metric counts cannot be negative")
    return EventMetrics(true_positive, false_positive, false_negative)


def false_alerts_per_camera_hour(false_positive: int, monitored_hours: float) -> float:
    if false_positive < 0 or monitored_hours <= 0:
        raise ValueError("counts must be non-negative and monitored_hours must be positive")
    return false_positive / monitored_hours


def capacity_estimate(sources: int, observations_per_source_per_minute: float, metadata_bytes: int) -> dict[str, float]:
    if sources < 1 or observations_per_source_per_minute < 0 or metadata_bytes < 0:
        raise ValueError("capacity inputs are invalid")
    rate_per_second = sources * observations_per_source_per_minute / 60
    bytes_per_day = rate_per_second * metadata_bytes * 86400
    return {"sources": float(sources), "observations_per_second": rate_per_second, "metadata_gb_per_day": bytes_per_day / 1_000_000_000}
