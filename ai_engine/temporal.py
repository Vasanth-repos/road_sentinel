from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from .reasoning import ObstructionCandidate


class CandidateState(StrEnum):
    observing = "observing"
    temporarily_stopped = "temporarily_stopped"
    stationary_candidate = "stationary_candidate"
    potential_obstruction = "potential_obstruction"
    pending_verification = "pending_verification"
    continued_observation = "continued_observation"
    no_longer_observed = "no_longer_observed"
    uncertain = "uncertain"
    expired = "expired"


@dataclass(frozen=True)
class TemporalDecision:
    track_id: int
    previous: CandidateState | None
    current: CandidateState
    reason: str


class ObstructionStateMachine:
    def __init__(self, confirmation_samples: int = 2, expiry_seconds: float = 15.0):
        if confirmation_samples < 1 or expiry_seconds <= 0:
            raise ValueError("invalid temporal thresholds")
        self.confirmation_samples = confirmation_samples
        self.expiry_seconds = expiry_seconds
        self._states: dict[int, CandidateState] = {}
        self._counts: dict[int, int] = {}
        self._last_seen: dict[int, float] = {}

    def update(self, candidate: ObstructionCandidate, timestamp_seconds: float) -> TemporalDecision:
        previous = self._states.get(candidate.track_id)
        self._last_seen[candidate.track_id] = timestamp_seconds
        if candidate.classification == "potential_obstruction":
            count = self._counts.get(candidate.track_id, 0) + 1
            self._counts[candidate.track_id] = count
            current = CandidateState.pending_verification if count >= self.confirmation_samples else CandidateState.potential_obstruction
        else:
            self._counts.pop(candidate.track_id, None)
            current = CandidateState.uncertain if candidate.classification == "legal_or_uncertain" else CandidateState.continued_observation
        self._states[candidate.track_id] = current
        return TemporalDecision(candidate.track_id, previous, current, "candidate observed; resolution requires authorized evidence")

    def forget(self, track_id: int) -> None:
        self._states.pop(track_id, None)
        self._counts.pop(track_id, None)
        self._last_seen.pop(track_id, None)

    def mark_missing(self, track_id: int, timestamp_seconds: float) -> TemporalDecision:
        previous = self._states.get(track_id)
        if previous is None:
            current = CandidateState.no_longer_observed
        elif timestamp_seconds - self._last_seen.get(track_id, timestamp_seconds) >= self.expiry_seconds:
            current = CandidateState.expired
        else:
            current = CandidateState.no_longer_observed
        self._states[track_id] = current
        return TemporalDecision(track_id, previous, current, "tracking loss does not resolve a hazard")

    def reset(self) -> None:
        self._states.clear()
        self._counts.clear()
        self._last_seen.clear()

