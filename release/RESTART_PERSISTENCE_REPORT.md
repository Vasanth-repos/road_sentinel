# Restart persistence report

In an isolated disposable database, a synthetic hazard was ingested, verified and resolved. After the PostGIS container restarted, a separate `psql` process observed `stage163-event` in `resolved` state, `alembic_version=0001_initial` and two lifecycle history rows.

Backend process restart and dashboard/mobile runtime restart were not separately automated in this stage. The main development database was not altered.
