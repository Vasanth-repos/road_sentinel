from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from road_sentinel.api import Clock, create_app
from road_sentinel.synthetic import synthetic_observations


NOW = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)


class FakeClock(Clock):
    def __init__(self, value: datetime = NOW) -> None:
        self.value = value

    def now(self) -> datetime:
        return self.value


def client(clock: FakeClock | None = None) -> TestClient:
    return TestClient(create_app(clock=clock or FakeClock()))


def source_headers() -> dict[str, str]:
    return {"X-Source-Token": "local-synthetic-source"}


def admin_headers() -> dict[str, str]:
    return {"X-Admin-Token": "local-synthetic-admin", "X-Role": "verifier"}


def test_versioned_health_ready_and_system_status() -> None:
    api = client()
    assert api.get("/health").json() == {"status": "ok"}
    assert api.get("/ready").status_code == 200
    assert api.get("/api/v1/system/status").json()["synthetic_data_only"] is True
    assert api.get("/docs").status_code == 200


def test_readiness_fails_closed_when_repository_is_unavailable() -> None:
    class UnavailableRepository:
        def ready(self) -> bool:
            return False

    api = TestClient(create_app(repository=UnavailableRepository()))
    assert api.get("/ready").status_code == 503


def test_security_headers_and_cors_are_explicit() -> None:
    api = client()
    response = api.get("/health", headers={"Origin": "http://localhost:5173"})
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"
    blocked = api.get("/health", headers={"Origin": "https://unapproved.example"})
    assert "access-control-allow-origin" not in blocked.headers


def test_geospatial_reads_fail_closed_without_database() -> None:
    api = client()
    assert api.get("/api/v1/road-segments").status_code == 503
    assert api.get("/api/v1/regions").status_code == 503
    assert api.get("/api/v1/static-advisories").status_code == 503


def test_verified_observation_becomes_advisory_with_explainable_decision() -> None:
    api = client()
    response = api.post("/api/v1/observations", json=synthetic_observations()["stationary_truck"], headers=source_headers())
    assert response.status_code == 201
    body = response.json()
    assert body["assurance"]["eligible_for_publication"] is True
    assert body["assurance"]["reason_codes"] == []
    assert len(api.get("/api/v1/advisories").json()) == 1


def test_unverified_low_confidence_and_unknown_coverage_are_suppressed() -> None:
    api = client()
    cases = synthetic_observations()
    for name in ("legal_parking", "low_confidence", "unknown_coverage"):
        assert api.post("/api/v1/observations", json=cases[name], headers=source_headers()).status_code == 201
    assert api.get("/api/v1/advisories").json() == []
    reasons = {reason for hazard in api.get("/api/v1/hazards").json() for reason in hazard["assurance"]["reason_codes"]}
    assert {"NOT_VERIFIED", "CONFIDENCE_BELOW_THRESHOLD", "COVERAGE_NOT_MONITORED"} <= reasons


def test_authentication_authorization_and_personal_data_rejection() -> None:
    api = client()
    payload = synthetic_observations()["stationary_truck"]
    assert api.post("/api/v1/observations", json=payload).status_code == 401
    payload["driver_name"] = "forbidden"
    assert api.post("/api/v1/observations", json=payload, headers=source_headers()).status_code == 422
    assert api.post("/api/v1/hazards/does-not-exist/verify", json={"reason": "review"}).status_code == 403


def test_expired_unhealthy_invalid_direction_and_coordinates_are_not_advisories() -> None:
    api = client()
    cases = synthetic_observations()
    for name in ("expired_hazard", "unhealthy_camera", "incorrect_direction", "invalid_coordinates"):
        assert api.post("/api/v1/observations", json=cases[name], headers=source_headers()).status_code == 201
    assert api.get("/api/v1/advisories").json() == []
    expired = api.get("/api/v1/hazards/synthetic-expired").json()
    assert expired["lifecycle_status"] == "expired"


def test_unknown_source_is_rejected_and_duplicate_is_rejected() -> None:
    api = client()
    cases = synthetic_observations()
    assert api.post("/api/v1/observations", json=cases["unauthorized_source"], headers=source_headers()).status_code == 403
    payload = cases["duplicate_observation"]
    assert api.post("/api/v1/observations", json=payload, headers=source_headers()).status_code == 201
    assert api.post("/api/v1/observations", json=payload, headers=source_headers()).status_code == 409


def test_source_to_segment_authorization_is_enforced() -> None:
    class RestrictedRepository:
        def ready(self) -> bool:
            return True

        def source_authorized(self, source_id: str, segment_id: str) -> bool:
            return False

    api = TestClient(create_app(repository=RestrictedRepository()))
    payload = synthetic_observations()["stationary_truck"]
    assert api.post("/api/v1/observations", json=payload, headers=source_headers()).status_code == 403


def test_authorized_verification_and_resolution_follow_lifecycle() -> None:
    api = client()
    payload = synthetic_observations()["resolution_candidate"]
    assert api.post("/api/v1/observations", json=payload, headers=source_headers()).status_code == 201
    assert api.post("/api/v1/hazards/synthetic-resolution/verify", json={"reason": "synthetic operator verification"}, headers=admin_headers()).status_code == 200
    resolved = api.post("/api/v1/hazards/synthetic-resolution/resolve", json={"reason": "synthetic removal confirmed"}, headers={**admin_headers(), "X-Role": "investigator"})
    assert resolved.status_code == 200
    assert resolved.json()["lifecycle_status"] == "resolved"
    assert api.get("/api/v1/advisories").json() == []


def test_concurrent_duplicate_submissions_have_one_winner() -> None:
    api = client()
    payload = synthetic_observations()["duplicate_observation"]

    def submit() -> int:
        return api.post("/api/v1/observations", json=payload, headers=source_headers()).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: submit(), range(2)))
    assert sorted(results) == [201, 409]
