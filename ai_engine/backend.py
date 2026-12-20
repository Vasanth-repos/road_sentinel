from __future__ import annotations

import time

import httpx

from road_sentinel.models import CoverageState, Direction, HazardType, Observation, Severity, SourceHealth, VerificationStatus

from .privacy import RoadLevelObservation


def to_backend_observation(value: RoadLevelObservation, *, severity: Severity = Severity.high, detection_confidence: float = 0.75) -> Observation:
    if not 0 <= detection_confidence <= 1:
        raise ValueError("detection_confidence must be between 0 and 1")
    return Observation(
        event_id=value.observation_id, hazard_type=HazardType.stationary_vehicle_obstruction,
        segment_id=value.segment_id, source_id=value.source_id, latitude=value.latitude, longitude=value.longitude,
        direction=Direction(value.direction), road_zone=value.road_zone, severity=severity,
        detection_confidence=detection_confidence, evidence_summary=value.evidence_summary[:500],
        observed_at=value.observed_at, expires_at=value.expires_at, source_health=SourceHealth(value.source_health),
        coverage_status=CoverageState.monitored, verification_status=VerificationStatus.unverified,
    )


def submit_observation(base_url: str, observation: Observation, source_token: str, *, timeout_seconds: float = 2.0, max_attempts: int = 2) -> dict[str, object]:
    if not source_token or max_attempts < 1:
        raise ValueError("source token and max_attempts are required")
    payload = observation.model_dump(mode="json")
    last_error: Exception | None = None
    for attempt in range(max_attempts):
        try:
            with httpx.Client(base_url=base_url, timeout=timeout_seconds) as client:
                response = client.post("/api/v1/observations", json=payload, headers={"X-Source-Token": source_token})
                response.raise_for_status()
                return response.json()
        except (httpx.TimeoutException, httpx.NetworkError) as exc:
            last_error = exc
            if attempt + 1 < max_attempts:
                time.sleep(0.05)
    raise RuntimeError("backend submission failed") from last_error
