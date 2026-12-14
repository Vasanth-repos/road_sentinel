from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence


@dataclass(frozen=True)
class EventEvaluation:
    true_positives: int
    false_positives: int
    false_negatives: int
    true_negatives: int
    precision: float
    recall: float
    f1: float
    false_alerts_per_camera_hour: float


def evaluate_events(
    ground_truth: Sequence[bool],
    predictions: Sequence[bool],
    *,
    camera_hours: float,
) -> EventEvaluation:
    if len(ground_truth) != len(predictions):
        raise ValueError("ground_truth and predictions must have the same length")
    if camera_hours <= 0:
        raise ValueError("camera_hours must be greater than zero")

    true_positives = sum(actual and predicted for actual, predicted in zip(ground_truth, predictions))
    false_positives = sum(not actual and predicted for actual, predicted in zip(ground_truth, predictions))
    false_negatives = sum(actual and not predicted for actual, predicted in zip(ground_truth, predictions))
    true_negatives = sum(not actual and not predicted for actual, predicted in zip(ground_truth, predictions))
    precision = true_positives / (true_positives + false_positives) if true_positives + false_positives else 0.0
    recall = true_positives / (true_positives + false_negatives) if true_positives + false_negatives else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return EventEvaluation(
        true_positives=true_positives,
        false_positives=false_positives,
        false_negatives=false_negatives,
        true_negatives=true_negatives,
        precision=precision,
        recall=recall,
        f1=f1,
        false_alerts_per_camera_hour=false_positives / camera_hours,
    )
