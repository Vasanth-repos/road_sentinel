# Phase 3 Database Test Report

Verified locally:

- ARM64 dependency installation: SQLAlchemy, Alembic, GeoAlchemy2, Psycopg, Shapely, PyProj and NumPy installed successfully.
- Python syntax compilation for `viashield/` and `migrations/`: passed.
- Docker Compose configuration validation: passed.
- Synthetic backend and geospatial tests: **18 passed, 1 HTTPX/Starlette deprecation warning**.

Blocked:

- Earlier Docker image pull and migration checks were blocked while the Docker engine was unavailable. Current verification: the Docker Linux engine is healthy, PostGIS 3.4.3 accepts connections, and a temporary ARM64 Python runner can create the project tables with libpq. Alembic revision-table persistence, persistence-after-restart, and full spatial repository integration remain open.

No database test result is claimed until the container starts successfully.

Review fixes verified: SQLAlchemy storage selection, transaction context management, scoped migration downgrade, geospatial read-route registration and Shapely transformation compatibility.
