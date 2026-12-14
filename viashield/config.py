from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    storage_mode: str = "memory"
    source_token: str = "local-synthetic-source"
    admin_token: str = "local-synthetic-admin"
    max_request_bytes: int = 64 * 1024
    minimum_confidence: float = 0.75
    maximum_observation_age_seconds: int = 24 * 60 * 60
    maximum_validity_seconds: int = 24 * 60 * 60
    shadow_mode: bool = False
    cors_origins: tuple[str, ...] = ("http://127.0.0.1:5173", "http://localhost:5173")

    @staticmethod
    def _is_placeholder(value: str) -> bool:
        lowered = value.strip().lower()
        return not lowered or lowered.startswith("replace-with-") or lowered in {"change-me", "local-synthetic-source", "local-synthetic-admin"}

    @classmethod
    def from_env(cls) -> "Settings":
        settings = cls(
            storage_mode=os.getenv("VIASHIELD_STORAGE", cls.storage_mode),
            source_token=os.getenv("VIASHIELD_SOURCE_TOKEN", os.getenv("ROADSENTINEL_SOURCE_TOKEN", cls.source_token)),
            admin_token=os.getenv("VIASHIELD_ADMIN_TOKEN", cls.admin_token),
            shadow_mode=os.getenv("VIASHIELD_SHADOW_MODE", "false").lower() == "true",
            cors_origins=tuple(origin.strip() for origin in os.getenv("VIASHIELD_CORS_ORIGINS", ",".join(cls.cors_origins)).split(",") if origin.strip()),
        )
        synthetic_only = os.getenv("VIASHIELD_SYNTHETIC_DATA_ONLY", "true").lower() == "true"
        if not synthetic_only and (cls._is_placeholder(settings.source_token) or cls._is_placeholder(settings.admin_token)):
            raise RuntimeError("non-synthetic mode requires non-placeholder source and admin tokens")
        if settings.storage_mode == "postgres" and cls._is_placeholder(os.getenv("VIASHIELD_DATABASE_URL", "")):
            raise RuntimeError("postgres mode requires an explicit database URL")
        if "*" in settings.cors_origins:
            raise RuntimeError("wildcard CORS origins are not permitted")
        return settings
