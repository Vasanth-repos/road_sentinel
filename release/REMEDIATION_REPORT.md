# Remediation report

## Completed

- Fixed `/ready` so it reports the configured storage mode instead of always claiming `in_memory`.
- Added a regression test for readiness configuration.
- Relaunched Docker Desktop and verified the documented local PostGIS override.
- Updated audit/progress records to distinguish healthy container status from unverified migration persistence.
- Added an evidence-based Phase 15 baseline and controlled-improvement boundary.
- Fixed Alembic online migration transaction handling with an explicit transaction scope.
- Fixed PostGIS repository flush ordering and shared `session_scope` availability.
- Verified clean isolated migration, `alembic_version=0001_initial`, repository add/get/list/duplicate behavior and record survival after container restart.

## Not closed

The existing main database was not altered during remediation. Its pre-existing schema/history must be assessed through a controlled migration plan before production-like use. AI accuracy, device UI, field validation, production security and model licensing remain open.
