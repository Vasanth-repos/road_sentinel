from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from math import hypot


class MotionState(StrEnum):
    moving = "moving"
    slowing = "slowing"
    temporarily_stopped = "temporarily_stopped"
    persistently_stationary = "persistently_stationary"
    uncertain = "motion_uncertain"


@dataclass(frozen=True)
class MotionEstimate:
    state: MotionState
    displacement: float
    stationary_duration_seconds: float
    samples: int
    tracking_stable: bool


class MotionEstimator:
    def __init__(self, movement_threshold_px: float = 3.0, stationary_seconds: float = 8.0, max_history: int = 32):
        if movement_threshold_px <= 0 or stationary_seconds <= 0 or max_history < 2:
            raise ValueError("invalid motion thresholds")
        self.movement_threshold_px = movement_threshold_px
        self.stationary_seconds = stationary_seconds
        self.max_history = max_history
        self._history: dict[int, list[tuple[float, float, float]]] = {}

    def update(self, track_id: int, position: tuple[float, float], timestamp: float, tracking_stable: bool = True, tolerance_px: float | None = None) -> MotionEstimate:
        history = self._history.setdefault(track_id, [])
        history.append((timestamp, position[0], position[1]))
        del history[:-self.max_history]
        if len(history) < 2:
            return MotionEstimate(MotionState.uncertain, 0.0, 0.0, len(history), tracking_stable)
        threshold = max(self.movement_threshold_px, tolerance_px or 0.0)
        displacement = hypot(history[-1][1] - history[0][1], history[-1][2] - history[0][2])
        duration = max(0.0, history[-1][0] - history[0][0])
        if not tracking_stable or duration <= 0:
            state = MotionState.uncertain
        elif displacement <= threshold and duration >= self.stationary_seconds:
            state = MotionState.persistently_stationary
        elif displacement <= threshold:
            state = MotionState.temporarily_stopped
        elif displacement / duration < threshold:
            state = MotionState.slowing
        else:
            state = MotionState.moving
        if state in {MotionState.moving, MotionState.slowing, MotionState.uncertain}:
            history[:] = history[-1:] if tracking_stable else []
            duration = 0.0
        return MotionEstimate(state, displacement, duration, len(history), tracking_stable)

    def forget(self, track_id: int) -> None:
        self._history.pop(track_id, None)

    def reset(self) -> None:
        self._history.clear()

