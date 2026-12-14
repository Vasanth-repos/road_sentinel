from __future__ import annotations

from secrets import compare_digest

from fastapi import Header, HTTPException, status

from .config import Settings


def require_source(settings: Settings, x_source_token: str | None = Header(default=None)) -> str:
    if not x_source_token or not compare_digest(x_source_token, settings.source_token):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="authorized source required")
    return "source"


def require_admin(settings: Settings, x_admin_token: str | None = Header(default=None), x_role: str | None = Header(default=None)) -> str:
    if not x_admin_token or not compare_digest(x_admin_token, settings.admin_token) or x_role not in {"verifier", "investigator", "system_administrator", "traffic_authority_operator", "maintenance_coordinator", "safety_analyst", "auditor"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="authorized role required")
    return x_role
