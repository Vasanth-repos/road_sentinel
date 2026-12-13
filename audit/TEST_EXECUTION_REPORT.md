# Test execution report

Current evidence collected on 2026-12-13:

- .venv\Scripts\python.exe -m pytest tests -q: 60 passed, 1 Starlette/httpx deprecation warning.
- Dashboard npm.cmd run test: 4 passed.
- Dashboard npm.cmd run build: passed; chunk-size warning.
- Backend loopback smoke: /health and dashboard HTTP returned 200; system status returned operational, memory, road-level privacy and synthetic-only flags.
- Android gradlew.bat testDebugUnitTest: blocked downloading Gradle 8.9 (SocketException: Permission denied).
- npm.cmd audit --omit=dev: blocked because no lockfile is present.
- Phase 11 and financial scripts passed when run with PYTHONPATH=.; outputs remain synthetic/illustrative.

The Android prior result recorded in project documentation is historical evidence and was not reproduced in the current environment.

