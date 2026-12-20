import pytest

from road_sentinel.validation import capacity_estimate, event_metrics, false_alerts_per_camera_hour


def test_event_metrics_are_deterministic() -> None:
    metrics = event_metrics(8, 2, 4)
    assert metrics.precision == pytest.approx(0.8)
    assert metrics.recall == pytest.approx(2 / 3)
    assert metrics.f1 == pytest.approx(0.7272727)


def test_false_alert_rate_requires_exposure() -> None:
    assert false_alerts_per_camera_hour(3, 2) == pytest.approx(1.5)
    with pytest.raises(ValueError):
        false_alerts_per_camera_hour(1, 0)


def test_capacity_model_is_explicitly_extrapolated() -> None:
    result = capacity_estimate(10, 6, 1000)
    assert result["observations_per_second"] == pytest.approx(1)
    assert result["metadata_gb_per_day"] == pytest.approx(0.0864)
