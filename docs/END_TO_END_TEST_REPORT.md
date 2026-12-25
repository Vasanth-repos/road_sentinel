# End-to-end test report

## 2026-12-25 project verification

| Check | Observed result |
| --- | --- |
| Backend regression suite | 96 tests passed. Starlette emitted one HTTPX deprecation warning. |
| Dashboard | 10 tests passed and the production build succeeded. In Edge, selecting a map marker opened its details. A simulated drive started and paused. Five repeated overview-to-driving-mode transitions completed without the previously reproduced Leaflet redraw exception. |
| PostgreSQL/PostGIS | Migrated an isolated database, registered a synthetic source and road, ingested a hazard (201), verified it (200), updated its maintenance task, and resolved it (200). The advisory count went from one to zero. A fresh application process read the resolved hazard and returned zero advisories. |
| Android | 12 unit tests passed and the debug APK built. Physical-device notification delivery and GPS behavior were unverified. |

On Windows ARM64 without native libpq, use the included pg8000 driver by setting the scheme of `ROAD_SENTINEL_DATABASE_URL` to `postgresql+pg8000://` for both Alembic and the application. The database check covered hazard persistence. Dashboard tasks and speed aggregates use in-memory storage. Synthetic detections exercised the lifecycle; this run did not measure model accuracy on road footage.

## Earlier phase results

Command: `\.venv\Scripts\python.exe -m scripts.run_phase9_demo`

Actual synthetic result: AI observation accepted (201), authorized verification accepted (200), eligible advisory count 1, maintenance task reached `awaiting_resolution_verification`, authorized resolution accepted (200), advisory count 0, signboard decision `warning / SLOW DOWN`, aggregate endpoint accepted three outcomes and returned counts 1/1/1. Privacy assertions reported raw frames, vehicle identity and individual speed upload as false.

Regression: 46 Python tests passed; dashboard Vitest 4 passed; Android unit tests 4 passed; dashboard Vite build passed. One existing Starlette/httpx deprecation warning remains.
# Phase 10 control validation

- Complete Python regression after Phase 10 controls: 53 passed, 1 existing Starlette/httpx deprecation warning.
- Shadow-mode public advisory isolation, global/source suspension, authorized resume, rollback authorization and default deployment-gate blocking are covered by `tests/test_phase10_controls.py`.
- Deterministic event metrics and capacity calculations are covered by `tests/test_phase10_validation.py`.

