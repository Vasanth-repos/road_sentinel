# Persistent backend integration

The fixed migration uses an explicit committed SQLAlchemy transaction. The PostGIS repository now flushes the observation before its foreign-keyed hazard row, imports shared session handling, enforces source-to-road authorization, reconstructs persisted Safety Assurance decisions and records every lifecycle transition.

Clean isolated verification produced 14 public tables and `alembic_version=0001_initial`. A separate process observed the hazard in `resolved` state and two lifecycle history entries after the container restarted. The existing main database was not modified.
