# Test execution report

Current evidence collected on 2026-12-13:

- .venv\Scripts\python.exe -m pytest tests -q: 60 passed, 1 Starlette/httpx deprecation warning.
- Dashboard npm.cmd run test: 4 passed.
- Dashboard npm.cmd run build: passed; chunk-size warning.
- Backend loopback smoke: /health and dashboard HTTP returned 200; system status returned operational, memory, road-level privacy and synthetic-only flags.
- Android gradlew.bat testDebugUnitTest: blocked downloading Gradle 8.9 (SocketException: Permission denied).
- npm.cmd audit --omit=dev: blocked because no lockfile is present.
- Phase 11 and financial scripts passed when run with PYTHONPATH=.; outputs remain synthetic/illustrative.
- Focused AI/config regression after remediation: 9 passed.
- Fixed YOLOX-S blank-frame benchmark: 0 detections, 84.83 ms median, 88.98 ms P95, 11.79 FPS; accuracy remains unmeasured.
- Dashboard npm audit reached the registry but the advisory endpoint failed in this environment; the reviewed dashboard lockfile is present.
- Android Gradle testDebugUnitTest --no-daemon: BUILD SUCCESSFUL; SDK XML compatibility warning; no device attached.
- Dashboard npm audit --omit=dev: 0 vulnerabilities after MapLibre/Zod dependency update.
- PostGIS container: healthy, pg_isready passed, PostGIS 3.4.3 verified; migration runner execution was attempted, but project tables were absent during restart persistence verification.

The Android prior result recorded in project documentation is historical evidence and was not reproduced in the current environment.

