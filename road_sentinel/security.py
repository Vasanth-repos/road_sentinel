from __future__ import annotations

from secrets import compare_digest

from fastapi import Header, HTTPException, status

from .config import AUTHORITY_ROLES, Settings


def require_source(settings: Settings, x_source_token: str | None = Header(default=None)) -> str:
    if not x_source_token or not compare_digest(x_source_token.encode(), settings.source_token.encode()):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="authorized source required")
    return "source"


def require_admin(settings: Settings, x_admin_token: str | None = Header(default=None), x_role: str | None = Header(default=None)) -> str:
    allowed_roles = AUTHORITY_ROLES if settings.admin_token == Settings.admin_token else {settings.admin_role}
    if not x_admin_token or not compare_digest(x_admin_token.encode(), settings.admin_token.encode()) or x_role not in allowed_roles:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="authorized role required")
    return x_role
