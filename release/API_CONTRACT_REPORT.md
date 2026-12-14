# API contract report

Verified request/response path in isolated PostGIS test:

- `POST /api/v1/observations` with `X-Source-Token` → 201 persisted candidate.
- Repeating the same event → 409 duplicate.
- `GET /api/v1/hazards/{hazard_id}` → persisted record.
- `POST /api/v1/hazards/{hazard_id}/verify` with authorized role → verified record and eligible decision.
- `GET /api/v1/advisories` → verified advisory, then empty after resolution.
- `POST /api/v1/hazards/{hazard_id}/resolve` with investigator role → resolved record.

The test used UTC timestamps and synthetic records. It did not claim public advisory delivery.
