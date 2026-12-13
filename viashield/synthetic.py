from __future__ import annotations

from datetime import datetime, timedelta, timezone


def synthetic_observations(now: datetime | None = None) -> dict[str, dict[str, object]]:
    current = (now or datetime(2026, 1, 1, 12, tzinfo=timezone.utc)).astimezone(timezone.utc)

    def base(event_id: str, **updates: object) -> dict[str, object]:
        value: dict[str, object] = {
            "event_id": event_id,
            "hazard_type": "stationary_vehicle_obstruction",
            "segment_id": "synthetic-segment-42",
            "source_id": "synthetic-camera-1",
            "latitude": 11.0168,
            "longitude": 76.9558,
            "direction": "northbound",
            "road_zone": "lane-1",
            "severity": "high",
            "detection_confidence": 0.92,
            "evidence_summary": "Synthetic fixed-camera evidence shows a truck blocking lane 1.",
            "observed_at": current.isoformat(),
            "expires_at": (current + timedelta(minutes=30)).isoformat(),
            "source_health": "healthy",
            "coverage_status": "monitored",
            "verification_status": "verified",
            "schema_version": "1.0",
        }
        value.update(updates)
        return value

    return {
        "stationary_truck": base("synthetic-truck-obstruction"),
        "legal_parking": base("synthetic-legal-parking", road_zone="lay-by", severity="low", evidence_summary="Synthetic evidence shows a vehicle fully inside a legal lay-by.", verification_status="unverified"),
        "normal_congestion": base("synthetic-congestion", severity="low", detection_confidence=0.55, evidence_summary="Synthetic frames show normal moving congestion.", verification_status="unverified"),
        "temporary_stop": base("synthetic-temporary-stop", severity="medium", verification_status="unverified"),
        "duplicate_observation": base("synthetic-duplicate"),
        "low_confidence": base("synthetic-low-confidence", detection_confidence=0.40),
        "expired_hazard": base("synthetic-expired", expires_at=(current - timedelta(seconds=1)).isoformat()),
        "incorrect_direction": base("synthetic-direction-unknown", direction="unknown"),
        "unhealthy_camera": base("synthetic-unhealthy-camera", source_health="unavailable"),
        "unauthorized_source": base("synthetic-unauthorized-source", source_id="unapproved-camera"),
        "invalid_coordinates": base("synthetic-invalid-coordinates", latitude=95.0, longitude=200.0),
        "unknown_coverage": base("synthetic-unknown-coverage", coverage_status="unknown_coverage"),
        "resolution_candidate": base("synthetic-resolution", verification_status="unverified"),
    }
