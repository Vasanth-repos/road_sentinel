import pytest

from ai_engine.evaluation import evaluate_events


def test_event_evaluation_reports_safety_metrics() -> None:
    result = evaluate_events(
        [True, False, True, False],
        [True, True, False, False],
        camera_hours=2.0,
    )

    assert result.true_positives == 1
    assert result.false_positives == 1
    assert result.false_negatives == 1
    assert result.true_negatives == 1
    assert result.precision == pytest.approx(0.5)
    assert result.recall == pytest.approx(0.5)
    assert result.f1 == pytest.approx(0.5)
    assert result.false_alerts_per_camera_hour == pytest.approx(0.5)


def test_event_evaluation_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError):
        evaluate_events([True], [], camera_hours=1.0)
    with pytest.raises(ValueError):
        evaluate_events([], [], camera_hours=0.0)
