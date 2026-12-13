from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from .calibration import CalibrationConfig, RoadZone
from shapely.geometry import Polygon
from .types import Detection


@dataclass(frozen=True)
class SyntheticScenario:
    name: str
    detections: tuple[tuple[float, Detection], ...]
    expected: str


def default_calibration() -> CalibrationConfig:
    return CalibrationConfig("synthetic-camera-1", "segment-anna-salai", 640, 480, "synthetic-v1", datetime(2026, 1, 1, tzinfo=timezone.utc), (RoadZone("eastbound-lane", Polygon([(200, 300), (500, 300), (500, 470), (200, 470)]), "active_lane", "eastbound"), RoadZone("shoulder", Polygon([(500, 300), (640, 300), (640, 470), (500, 470)]), "shoulder", "eastbound")))


def scenarios() -> tuple[SyntheticScenario, ...]:
    def truck(x: float, y: float = 390) -> Detection:
        return Detection(7, "truck", 0.92, x, y, x + 45, y + 45)
    return (SyntheticScenario("stationary_active_lane_truck", tuple((float(t), truck(320)) for t in range(0, 13, 2)), "potential_obstruction"), SyntheticScenario("moving_traffic", tuple((float(t), truck(220 + t * 8)) for t in range(0, 13, 2)), "continue_observation"), SyntheticScenario("legal_shoulder_stop", tuple((float(t), truck(520)) for t in range(0, 13, 2)), "legal_or_uncertain"))

