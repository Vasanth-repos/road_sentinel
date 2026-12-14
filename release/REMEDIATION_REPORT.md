# Remediation report

## Completed

- Fixed `/ready` so it reports the configured storage mode instead of always claiming `in_memory`.
- Added a regression test for readiness configuration.
- Relaunched Docker Desktop and verified the documented local PostGIS override.
- Updated audit/progress records to distinguish healthy container status from unverified migration persistence.
- Added an evidence-based Phase 15 baseline and controlled-improvement boundary.

## Not closed

The Alembic revision table is absent after a clean test migration, so no release claim is made for durable database integration. AI accuracy, device UI, field validation, production security and model licensing also remain open.
