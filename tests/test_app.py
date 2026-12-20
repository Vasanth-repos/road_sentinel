from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app import Clock, create_app
from road_sentinel.config import Settings


class FakeClock(Clock):
    def __init__(self, value: datetime) -> None:
        self.value = value

    def now(self) -> datetime:
        return self.value


NOW = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)


def event(**overrides: object) -> dict[str, object]:
    value: dict[str, object] = {
        "event_id": "evt-1",
        "source_id": "synthetic-camera-1",
        "segment_id": "segment-42",
        "direction": "northbound",
        "observed_at": NOW.isoformat(),
        "expires_at": (NOW + timedelta(minutes=30)).isoformat(),
        "evidence_status": "verified",
        "coverage_status": "known",
        "hazard_type": "stationary_vehicle_obstruction",
    }
    value.update(overrides)
    return value


def client() -> TestClient:
    return TestClient(create_app(clock=FakeClock(NOW)))


def test_verified_event_is_published_and_advisory_is_returned() -> None:
    api = client()
    response = api.post("/events", json=event(), headers={"X-Source-Token": "local-synthetic-source"})
    assert response.status_code == 201
    assert response.json()["state"] == "published"
    assert len(api.get("/advisories").json()) == 1


def test_authentication_is_required() -> None:
    assert client().post("/events", json=event()).status_code == 401


def test_readiness_reports_configured_storage_mode() -> None:
    api = TestClient(create_app(settings=Settings(storage_mode="memory")))
    assert api.get("/ready").json() == {"status": "ready", "storage": "memory"}


def test_pending_or_unknown_coverage_is_not_published() -> None:
    api = client()
    response = api.post(
        "/events",
        json=event(evidence_status="pending", coverage_status="unknown"),
        headers={"X-Source-Token": "local-synthetic-source"},
    )
    assert response.status_code == 201
    assert response.json()["state"] == "pending_review"
    assert api.get("/advisories").json() == []


def test_stale_event_is_rejected() -> None:
    response = client().post(
        "/events",
        json=event(expires_at=(NOW - timedelta(seconds=1)).isoformat()),
        headers={"X-Source-Token": "local-synthetic-source"},
    )
    assert response.status_code == 422


def test_duplicate_event_is_rejected() -> None:
    api = client()
    headers = {"X-Source-Token": "local-synthetic-source"}
    assert api.post("/events", json=event(), headers=headers).status_code == 201
    assert api.post("/events", json=event(), headers=headers).status_code == 409


def test_expired_advisory_is_not_returned() -> None:
    clock = FakeClock(NOW)
    api = TestClient(create_app(clock=clock))
    headers = {"X-Source-Token": "local-synthetic-source"}
    assert api.post("/events", json=event(), headers=headers).status_code == 201
    clock.value = NOW + timedelta(hours=1)
    assert api.get("/advisories").json() == []
