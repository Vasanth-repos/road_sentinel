# Backend Architecture

Phase 2 is a single FastAPI process with explicit module boundaries:

- `road_sentinel/api.py`: versioned routes, compatibility routes, request limits and OpenAPI.
- `road_sentinel/config.py`: environment configuration and prototype thresholds.
- `road_sentinel/models.py`: strict Pydantic schemas and enums; unexpected fields are rejected.
- `road_sentinel/assurance.py`: explainable, fail-closed Safety Assurance Engine.
- `road_sentinel/lifecycle.py`: explicit state-transition rules; expiry is not resolution.
- `road_sentinel/coverage.py`: coverage publication gate.
- `road_sentinel/repository.py`: repository protocol and in-memory implementation.
- `road_sentinel/service.py`: ingestion, verification, resolution and advisory orchestration.
- `road_sentinel/security.py`: source-token and role-token authorization.
- `road_sentinel/synthetic.py`: deterministic, labelled test scenarios.

The repository boundary is ready for a later PostgreSQL/PostGIS adapter, but no database is included. Only road-level synthetic metadata is stored. Raw video, faces, plates, driver identity, personal GPS history and persistent vehicle IDs are not accepted by the schema.

All dynamic publication is fail-closed when source health, coverage, confidence, evidence, direction, geography, verification or time validity is insufficient.
