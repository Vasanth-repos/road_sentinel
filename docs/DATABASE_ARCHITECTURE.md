# Database Architecture

Phase 3 adds a PostgreSQL/PostGIS persistence boundary without coupling API code to SQLAlchemy models. `road_sentinel/database.py` owns engine/session creation, `road_sentinel/db_models.py` defines normalized entities, and Alembic owns schema evolution.

The intended runtime is the ARM64 `postgis/postgis:16-3.4` Linux container in `docker-compose.yml`. The host uses pure-Python Psycopg because a Windows ARM64 `psycopg-binary` wheel was unavailable. Database errors must produce degraded/unavailable status, never an empty safe-looking advisory response.

Set `ROAD_SENTINEL_STORAGE=postgres` (or legacy `VIASHIELD_STORAGE=postgres`) to select the SQLAlchemy repository. The default remains `memory` so synthetic regression tests do not accidentally require an unavailable database. In memory mode, geospatial read endpoints return `503` instead of an empty response that could imply that no roads or hazards exist.

The PostgreSQL repository requires authorized source and road-segment seed rows before observation insertion; this prevents unregistered sources from becoming persisted hazards.
