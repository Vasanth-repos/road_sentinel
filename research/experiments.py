from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Callable

from road_sentinel.assurance import SafetyAssuranceEngine
from road_sentinel.config import Settings
from road_sentinel.models import Observation
from road_sentinel.repository import InMemoryHazardRepository
from road_sentinel.synthetic import synthetic_observations


@dataclass(frozen=True)
class ExperimentResult:
    name: str
    true_positive: int
    false_positive: int
    false_negative: int
    precision: float
    recall: float
    f1: float
    sample_count: int
    data_kind: str = "synthetic fixture; not field evidence"


def _score(name: str, accepted: set[str], truth: set[str], total: int) -> ExperimentResult:
    tp = len(accepted & truth)
    fp = len(accepted - truth)
    fn = len(truth - accepted)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return ExperimentResult(name, tp, fp, fn, precision, recall, f1, total)


def run_comparative_experiment() -> list[ExperimentResult]:
    cases = synthetic_observations(datetime(2026, 1, 1, 12, tzinfo=timezone.utc))
    # The fixture definition declares exactly one qualifying obstruction.
    truth = {"stationary_truck"}
    parsed = {name: Observation.model_validate(payload) for name, payload in cases.items() if name not in {"unauthorized_source", "duplicate_observation"}}
    direct = {name for name, value in parsed.items() if value.detection_confidence >= 0.50}
    assurance = SafetyAssuranceEngine(Settings(), InMemoryHazardRepository(), {"synthetic-camera-1"})
    assured = {name for name, value in parsed.items() if assurance.evaluate(value, datetime(2026, 1, 1, 12, tzinfo=timezone.utc), check_duplicate=False).eligible_for_publication}
    return [_score("direct confidence publication", direct, truth, len(parsed)), _score("full Safety Assurance Engine", assured, truth, len(parsed))]


def run_assurance_ablation() -> list[dict[str, object]]:
    cases = synthetic_observations(datetime(2026, 1, 1, 12, tzinfo=timezone.utc))
    truth = {"stationary_truck"}
    now = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)

    def accepts(value: Observation, removed: str | None) -> bool:
        checks: dict[str, bool] = {
            "freshness": value.expires_at > now and value.observed_at <= now,
            "source_health": value.source_health == "healthy",
            "coverage": value.coverage_status == "monitored",
            "verification": value.verification_status.value == "verified",
            "confidence": value.detection_confidence >= 0.75,
            "direction": value.direction.value != "unknown",
            "geography": -90 <= value.latitude <= 90 and -180 <= value.longitude <= 180,
        }
        return all(result for check, result in checks.items() if check != removed)

    results = []
    parsed = {name: Observation.model_validate(payload) for name, payload in cases.items() if name not in {"unauthorized_source", "duplicate_observation"}}
    for removed in [None, "freshness", "source_health", "coverage", "verification", "confidence", "direction"]:
        accepted = {name for name, value in parsed.items() if accepts(value, removed)}
        score = _score("full" if removed is None else f"without {removed}", accepted, truth, len(parsed))
        results.append(asdict(score))
    return results
