import pytest

from viashield.config import Settings


def test_non_synthetic_mode_rejects_placeholder_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIASHIELD_SYNTHETIC_DATA_ONLY", "false")
    monkeypatch.setenv("VIASHIELD_SOURCE_TOKEN", "replace-with-a-local-development-token")
    monkeypatch.setenv("VIASHIELD_ADMIN_TOKEN", "replace-with-a-local-admin-token")
    with pytest.raises(RuntimeError, match="non-placeholder"):
        Settings.from_env()


def test_synthetic_mode_allows_local_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIASHIELD_SYNTHETIC_DATA_ONLY", "true")
    monkeypatch.delenv("VIASHIELD_SOURCE_TOKEN", raising=False)
    monkeypatch.delenv("ROADSENTINEL_SOURCE_TOKEN", raising=False)
    monkeypatch.delenv("VIASHIELD_ADMIN_TOKEN", raising=False)
    assert Settings.from_env().storage_mode == "memory"


def test_wildcard_cors_is_rejected(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VIASHIELD_CORS_ORIGINS", "*")
    with pytest.raises(RuntimeError, match="wildcard CORS"):
        Settings.from_env()
