from collections import Counter
from datetime import datetime, timedelta
from math import ceil
from statistics import median
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .compliance import evaluate_measurement
from .decision import SignboardDecisionEngine
from .models import ComplianceOutcome, Measurement, SignboardMessage, SpeedLimit
from .simulator import SimulatorConfig, TrafficSimulator


class CorridorInput(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    speed: int = Field(default=68, ge=0, le=120)
    limit: int = Field(default=50, ge=20, le=120)
    uncertainty: int = Field(default=2, ge=0, le=15)
    age: int = Field(default=0, ge=-5, le=20)
    targets: int = Field(default=1, ge=0, le=3)
    calibration: Literal["valid", "invalid"] = "valid"
    sensor: Literal["healthy", "unavailable"] = "healthy"
    network: Literal["online", "offline"] = "online"
    direction: Literal["eastbound", "westbound"] = "eastbound"
    record: Literal["verified", "expired", "conflicting", "wrong_site"] = "verified"
    controller: bool = True
    scenario: Literal["sustained", "rebound", "missing"] = "sustained"


class Distribution(BaseModel):
    samples: int
    median: float | None
    p85: float | None
    above: int
    uncertain: int
    within: int


class Station(BaseModel):
    site: str
    before: Distribution
    after: Distribution


class CorridorResult(BaseModel):
    synthetic: Literal[True] = True
    corridor: Literal["village-east-v1"] = "village-east-v1"
    evaluated_at: datetime
    board: SignboardMessage
    stations: list[Station]
    review: str


def distribution(seed: int, mean: int | None, limit: SpeedLimit, now: datetime) -> Distribution:
    if mean is None:
        return Distribution(samples=0, median=None, p85=None, above=0, uncertain=0, within=0)
    simulator = TrafficSimulator(SimulatorConfig(seed=seed, speed_mean_kmh=mean))
    batch = simulator.measurements(60, now - timedelta(seconds=59))
    speeds = sorted(m.measured_speed_kmh for m in batch)
    counts = Counter(evaluate_measurement(m, limit, expected_direction="eastbound", now=m.measured_at)[0]
                     for m in batch)
    return Distribution(samples=len(batch), median=round(median(speeds), 1),
                        p85=round(speeds[ceil(.85 * len(speeds)) - 1], 1),
                        above=counts[ComplianceOutcome.above_limit],
                        uncertain=counts[ComplianceOutcome.uncertain],
                        within=counts[ComplianceOutcome.within_limit])


def simulate(case: CorridorInput, now: datetime) -> CorridorResult:
    limit = SpeedLimit(segment_id="village-east-v1", direction="eastbound", source="synthetic-authority",
                       speed_limit_kmh=case.limit, valid_from=now - timedelta(hours=1),
                       valid_until=now if case.record == "expired" else now + timedelta(hours=1),
                       verification_status="verified" if case.record in {"verified", "expired"} else "unverified")
    reading = Measurement(measurement_id="preview", source_id="synthetic-signboard-sensor",
                          direction=case.direction, measured_speed_kmh=case.speed,
                          uncertainty_kmh=case.uncertainty, measured_at=now - timedelta(seconds=case.age),
                          calibration_status=case.calibration, sensor_quality=case.sensor,
                          target_count=case.targets, target_attribution="single_reliable_approaching"
                          if case.targets == 1 else "ambiguous")
    board = SignboardDecisionEngine().decide(
        reading if case.network == "online" else None, limit, expected_direction="eastbound",
        controller_available=case.controller, now=now)
    stations = []
    if case.record != "verified":
        review = "Check the limit record and site before comparing speeds."
    else:
        crossing = {"sustained": 44, "rebound": 67, "missing": None}[case.scenario]
        for i, (site, before, after) in enumerate([
            ("A · Upstream", 68, 68), ("B · Feedback board", 63, 47), ("C · Village crossing", 61, crossing)
        ]):
            stations.append(Station(site=site, before=distribution(100+i, before, limit, now),
                                    after=distribution(200+i, after, limit, now)))
        final = stations[-1]
        if final.after.p85 is None:
            review = "Crossing data missing. Inspect the counter before drawing conclusions."
        elif final.after.p85 >= final.before.p85:
            review = "Crossing P85 did not fall. Review sight lines, markings and sign placement."
        else:
            review = "Crossing P85 fell in this simulation. No real-world effect has been measured."
    return CorridorResult(evaluated_at=now, board=board, stations=stations, review=review)
