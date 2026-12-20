import pytest

from road_sentinel.config import Settings


def test_non_synthetic_mode_rejects_placeholder_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ROAD_SENTINEL_SYNTHETIC_DATA_ONLY", "false")
    monkeypatch.setenv("ROAD_SENTINEL_SOURCE_TOKEN", "replace-with-a-local-development-token")
    monkeypatch.setenv("ROAD_SENTINEL_ADMIN_TOKEN", "replace-with-a-local-admin-token")
    with pytest.raises(RuntimeError, match="non-placeholder"):
        Settings.from_env()


def test_synthetic_mode_allows_local_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ROAD_SENTINEL_SYNTHETIC_DATA_ONLY", "true")
    monkeypatch.delenv("ROAD_SENTINEL_SOURCE_TOKEN", raising=False)
    monkeypatch.delenv("VIASHIELD_SOURCE_TOKEN", raising=False)
    monkeypatch.delenv("ROADSENTINEL_SOURCE_TOKEN", raising=False)
    monkeypatch.delenv("ROAD_SENTINEL_ADMIN_TOKEN", raising=False)
    monkeypatch.delenv("VIASHIELD_ADMIN_TOKEN", raising=False)
    assert Settings.from_env().storage_mode == "memory"


def test_legacy_viashield_env_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ROAD_SENTINEL_ADMIN_TOKEN", raising=False)
    monkeypatch.setenv("VIASHIELD_ADMIN_TOKEN", "legacy-admin-token-123")
    assert Settings.from_env().admin_token == "legacy-admin-token-123"


def test_wildcard_cors_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ROAD_SENTINEL_CORS_ORIGINS", "*")
    with pytest.raises(RuntimeError, match="wildcard CORS"):
        Settings.from_env()
