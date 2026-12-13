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

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            storage_mode=os.getenv("VIASHIELD_STORAGE", cls.storage_mode),
            source_token=os.getenv("VIASHIELD_SOURCE_TOKEN", os.getenv("ROADSENTINEL_SOURCE_TOKEN", cls.source_token)),
            admin_token=os.getenv("VIASHIELD_ADMIN_TOKEN", cls.admin_token),
            shadow_mode=os.getenv("VIASHIELD_SHADOW_MODE", "false").lower() == "true",
        )
