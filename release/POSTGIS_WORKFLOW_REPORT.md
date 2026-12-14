# PostGIS workflow report

- Image: `postgis/postgis:16-3.4`; host Docker engine: aarch64; image/runtime: amd64 under explicit local emulation.
- PostgreSQL 16.4 and PostGIS 3.4.3.
- `pg_isready` passed after restart.
- Isolated migration, API CRUD, foreign-key ordering, duplicate handling and restart persistence passed.
- Native ARM64 image/performance and main-database migration-history adoption remain open.
