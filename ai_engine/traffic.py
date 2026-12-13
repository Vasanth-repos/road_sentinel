from __future__ import annotations

from dataclasses import dataclass

from .motion import MotionState


@dataclass(frozen=True)
class TrafficContext:
    moving_count: int
    stationary_count: int
    queue_ratio: float
    state: str
    explanation: str


def analyse_traffic(states: list[MotionState], lane_occupancy: int) -> TrafficContext:
    moving = sum(state in {MotionState.moving, MotionState.slowing} for state in states)
    stationary = sum(state in {MotionState.temporarily_stopped, MotionState.persistently_stationary} for state in states)
    total = max(1, len(states))
    ratio = stationary / total
    if lane_occupancy >= 3 and ratio >= 0.6:
        state, explanation = "congestion", "multiple vehicles show coordinated stopping or slow movement"
    elif moving == 0 and stationary > 0:
        state, explanation = "queue_or_stop", "no nearby moving vehicle evidence"
    elif ratio > 0.35:
        state, explanation = "stop_and_go", "mixed local movement and stopping"
    else:
        state, explanation = "normal", "nearby traffic is predominantly moving"
    return TrafficContext(moving, stationary, ratio, state, explanation)

