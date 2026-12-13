from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Iterable

from shapely.geometry import Point, Polygon


@dataclass(frozen=True)
class RoadZone:
    name: str
    polygon: Polygon
    zone_type: str
    direction: str = "unknown"

    def __post_init__(self) -> None:
        if self.polygon.is_empty or not self.polygon.is_valid or self.polygon.area <= 0:
            raise ValueError(f"invalid polygon for zone {self.name}")
        if self.zone_type not in {"active_lane", "shoulder", "legal_parking", "layby", "intersection_wait", "signal_stop", "exclusion"}:
            raise ValueError("unsupported road zone type")


@dataclass(frozen=True)
class CalibrationConfig:
    source_id: str
    segment_id: str
    width: int
    height: int
    version: str
    calibrated_at: datetime
    zones: tuple[RoadZone, ...]
    status: str = "valid"

    def __post_init__(self) -> None:
        if self.width < 1 or self.height < 1 or not self.source_id or not self.segment_id:
            raise ValueError("invalid calibration metadata")
        if self.status not in {"valid", "invalid", "suspended"}:
            raise ValueError("invalid calibration status")

    def containing_zones(self, point: tuple[float, float]) -> tuple[RoadZone, ...]:
        location = Point(point)
        return tuple(zone for zone in self.zones if zone.polygon.covers(location))

    def lane_for(self, point: tuple[float, float]) -> RoadZone | None:
        return next((zone for zone in self.containing_zones(point) if zone.zone_type == "active_lane"), None)

    def is_excluded(self, point: tuple[float, float]) -> bool:
        return any(zone.zone_type in {"legal_parking", "shoulder", "layby", "exclusion", "intersection_wait", "signal_stop"} for zone in self.containing_zones(point))


def validate_calibration(config: CalibrationConfig) -> CalibrationConfig:
    if config.status != "valid":
        raise ValueError("calibration is not valid")
    if not config.zones or not any(zone.zone_type == "active_lane" for zone in config.zones):
        raise ValueError("at least one active lane zone is required")
    return config


def road_contact_point(box: tuple[float, float, float, float]) -> tuple[float, float]:
    x1, _, x2, y2 = box
    return ((x1 + x2) / 2.0, y2)

