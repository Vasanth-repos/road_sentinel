import pytest
from fastapi.testclient import TestClient

from app import create_app
from road_sentinel.config import Settings
from road_sentinel.database import database_url


def test_database_requires_explicit_credentials(monkeypatch):
    for key in ("ROAD_SENTINEL_DATABASE_URL", "VIASHIELD_DATABASE_URL"):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(RuntimeError, match="DATABASE_URL"):
        database_url()


def test_custom_authority_token_is_bound_to_its_configured_role():
    settings = Settings(admin_token="unit-test-credential", admin_role="safety_analyst")
    client = TestClient(create_app(settings=settings))
    headers = {"X-Admin-Token": settings.admin_token, "X-Role": "safety_analyst"}
    assert client.get("/api/v1/dashboard/summary", headers=headers).status_code == 200
    headers["X-Role"] = "system_administrator"
    assert client.get("/api/v1/dashboard/summary", headers=headers).status_code == 403


def test_demo_authority_token_is_local_only():
    client = TestClient(create_app(), client=("192.0.2.1", 1234))
    headers = {"X-Admin-Token": Settings.admin_token, "X-Role": "safety_analyst"}
    assert client.get("/api/v1/dashboard/summary", headers=headers).status_code == 403


def test_streamed_body_size_boundary():
    client = TestClient(create_app(settings=Settings(max_request_bytes=8)))
    assert client.get("/health").status_code == 200
    for tail, expected in [(b"5678", 200), (b"56789", 413)]:
        response = client.request("GET", "/health", content=iter([b"1234", tail]))
        assert response.status_code == expected
