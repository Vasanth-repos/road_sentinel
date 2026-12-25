from __future__ import annotations

import os
from dataclasses import dataclass

AUTHORITY_ROLES = frozenset({
    "verifier", "investigator", "system_administrator", "traffic_authority_operator",
    "maintenance_coordinator", "safety_analyst", "auditor",
})

@dataclass(frozen=True)
class Settings:
    storage_mode: str = "memory"
    source_token: str = "local-synthetic-source"
    admin_token: str = "local-synthetic-admin"
    admin_role: str = "traffic_authority_operator"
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

    @staticmethod
    def _env(primary: str, legacy: str, default: str = "") -> str:
        return os.getenv(primary, os.getenv(legacy, default))

    @classmethod
    def from_env(cls) -> "Settings":
        settings = cls(
            admin_role=os.getenv("ROAD_SENTINEL_ADMIN_ROLE", cls.admin_role),
            storage_mode=cls._env("ROAD_SENTINEL_STORAGE", "VIASHIELD_STORAGE", cls.storage_mode),
            source_token=os.getenv(
                "ROAD_SENTINEL_SOURCE_TOKEN",
                os.getenv("VIASHIELD_SOURCE_TOKEN", os.getenv("ROADSENTINEL_SOURCE_TOKEN", cls.source_token)),
            ),
            admin_token=cls._env("ROAD_SENTINEL_ADMIN_TOKEN", "VIASHIELD_ADMIN_TOKEN", cls.admin_token),
            shadow_mode=cls._env("ROAD_SENTINEL_SHADOW_MODE", "VIASHIELD_SHADOW_MODE", "false").lower() == "true",
            cors_origins=tuple(
                origin.strip()
                for origin in cls._env("ROAD_SENTINEL_CORS_ORIGINS", "VIASHIELD_CORS_ORIGINS", ",".join(cls.cors_origins)).split(",")
                if origin.strip()
            ),
        )
        synthetic_only = cls._env("ROAD_SENTINEL_SYNTHETIC_DATA_ONLY", "VIASHIELD_SYNTHETIC_DATA_ONLY", "true").lower() == "true"
        if not synthetic_only and (cls._is_placeholder(settings.source_token) or cls._is_placeholder(settings.admin_token)):
            raise RuntimeError("non-synthetic mode requires non-placeholder source and admin tokens")
        if settings.storage_mode not in {"memory", "postgres"}:
            raise RuntimeError("unsupported storage mode")
        if settings.admin_role not in AUTHORITY_ROLES:
            raise RuntimeError("unsupported authority role")
        if settings.admin_token == settings.source_token:
            raise RuntimeError("authority and source credentials must be distinct")
        if settings.storage_mode == "postgres" and cls._is_placeholder(cls._env("ROAD_SENTINEL_DATABASE_URL", "VIASHIELD_DATABASE_URL", "")):
            raise RuntimeError("postgres mode requires an explicit database URL")
        if "*" in settings.cors_origins:
            raise RuntimeError("wildcard CORS origins are not permitted")
        return settings
