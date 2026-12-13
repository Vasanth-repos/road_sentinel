from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass

from .models import CalibrationStatus, Direction, Measurement, SensorQuality, TargetAttribution


@dataclass(frozen=True)
class SimulatorConfig:
    seed: int = 8
    vehicle_arrival_rate_per_minute: float = 6.0
    speed_mean_kmh: float = 52.0
    speed_stddev_kmh: float = 8.0
    speed_limit_kmh: float = 50.0
    target_count: int = 1
    direction: Direction = Direction.eastbound
    uncertainty_kmh: float = 2.0


class TrafficSimulator:
    def __init__(self, config: SimulatorConfig = SimulatorConfig()):
        if config.vehicle_arrival_rate_per_minute < 0 or config.target_count < 0:
            raise ValueError("invalid simulator configuration")
        self.config = config
        self.random = random.Random(config.seed)

    def measurements(self, count: int = 10, start: datetime | None = None) -> tuple[Measurement, ...]:
        timestamp = (start or datetime.now(timezone.utc)).astimezone(timezone.utc)
        values = []
        for index in range(count):
            values.append(Measurement(measurement_id=f"synthetic-speed-{index + 1}", source_id="synthetic-signboard-sensor", measured_speed_kmh=max(0, self.random.gauss(self.config.speed_mean_kmh, self.config.speed_stddev_kmh)), direction=self.config.direction, measured_at=timestamp + timedelta(seconds=index), uncertainty_kmh=self.config.uncertainty_kmh, sensor_quality=SensorQuality.healthy, calibration_status=CalibrationStatus.valid, target_attribution=TargetAttribution.single_reliable_approaching if self.config.target_count == 1 else TargetAttribution.multiple_targets, target_count=self.config.target_count, synthetic=True))
        return tuple(values)
