# Backend Architecture

Phase 2 is a single FastAPI process with explicit module boundaries:

- `viashield/api.py`: versioned routes, compatibility routes, request limits and OpenAPI.
- `viashield/config.py`: environment configuration and prototype thresholds.
- `viashield/models.py`: strict Pydantic schemas and enums; unexpected fields are rejected.
- `viashield/assurance.py`: explainable, fail-closed Safety Assurance Engine.
- `viashield/lifecycle.py`: explicit state-transition rules; expiry is not resolution.
- `viashield/coverage.py`: coverage publication gate.
- `viashield/repository.py`: repository protocol and in-memory implementation.
- `viashield/service.py`: ingestion, verification, resolution and advisory orchestration.
- `viashield/security.py`: source-token and role-token authorization.
- `viashield/synthetic.py`: deterministic, labelled test scenarios.

The repository boundary is ready for a later PostgreSQL/PostGIS adapter, but no database is included. Only road-level synthetic metadata is stored. Raw video, faces, plates, driver identity, personal GPS history and persistent vehicle IDs are not accepted by the schema.

All dynamic publication is fail-closed when source health, coverage, confidence, evidence, direction, geography, verification or time validity is insufficient.
