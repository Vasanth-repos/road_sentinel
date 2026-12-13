# API Reference

Run locally with `uvicorn app:app --host 127.0.0.1 --port 8000`. Swagger UI is available at `/docs`; OpenAPI JSON is at `/openapi.json`.

## Public/read endpoints

- `GET /health` — process health.
- `GET /ready` — in-memory readiness.
- `GET /api/v1/hazards` — stored hazard records, including suppressed records.
- `GET /api/v1/hazards/{hazard_id}` — one hazard and its assurance decision/audit history.
- `GET /api/v1/advisories` — only eligible, verified, unexpired hazards.
- `GET /api/v1/coverage` — source coverage and health states.
- `GET /api/v1/system/status` — explicit synthetic/in-memory status.
- `GET /api/v1/road-segments` and `/api/v1/road-segments/{segment_id}` — verified road metadata; unavailable storage returns 503.
- `GET /api/v1/regions` — indexed regions; unavailable storage returns 503.
- `GET /api/v1/regions/{region_id}/advisories` and `/coverage` — bounded regional data.
- `GET /api/v1/static-advisories` — verified static road advisories.

## Protected endpoints

- `POST /api/v1/observations` — requires `X-Source-Token` and accepts only the strict observation schema.
- `POST /api/v1/hazards/{hazard_id}/verify` — requires `X-Admin-Token` and `X-Role: verifier` or `investigator`.
- `POST /api/v1/hazards/{hazard_id}/resolve` — requires the same role authorization.

The local default credentials are `local-synthetic-source` and `local-synthetic-admin`; configure real secrets through environment variables before any deployment. The legacy `/events` and `/advisories` routes remain only for Milestone 1 compatibility.
