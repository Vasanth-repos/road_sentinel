# Shadow-mode architecture

Shadow mode is a backend control, not a UI convention. Observations may be processed and aggregate metrics recorded, but `/api/v1/advisories` returns an empty public feed while shadow mode is enabled. No voice warning, physical signboard, enforcement action or emergency dispatch is connected. Access is role-protected and data remains synthetic/in-memory in this phase.

Controls and tests: `ROAD_SENTINEL_SHADOW_MODE=true` (or legacy `VIASHIELD_SHADOW_MODE=true`), `GET /api/v1/operations/status`, and `tests/test_phase10_controls.py`. Shadow records must not be copied into a public regional feed.
