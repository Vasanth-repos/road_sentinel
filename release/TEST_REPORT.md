# Test report

Commands and observed results:

- `.venv\Scripts\python.exe -m pytest -q`: **64 passed, 1 warning**.
- `dashboard\npm.cmd run test`: **4 passed**.
- `dashboard\npm.cmd run build`: passed.
- `mobile_app\gradlew.bat testDebugUnitTest --no-daemon`: passed; no emulator/device was attached.
- `git diff --check`: passed.
- `npm audit --omit=dev`: **not verified**; registry audit endpoint was unavailable in the run.

The warning is the existing Starlette/httpx deprecation notice. No skipped critical test is counted as passing.
