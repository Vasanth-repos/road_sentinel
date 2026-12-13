# End-to-end test report

Command: `\.venv\Scripts\python.exe -m scripts.run_phase9_demo`

Actual synthetic result: AI observation accepted (201), authorized verification accepted (200), eligible advisory count 1, maintenance task reached `awaiting_resolution_verification`, authorized resolution accepted (200), advisory count 0, signboard decision `warning / SLOW DOWN`, aggregate endpoint accepted three outcomes and returned counts 1/1/1. Privacy assertions reported raw frames, vehicle identity and individual speed upload as false.

Regression: 46 Python tests passed; dashboard Vitest 4 passed; Android unit tests 4 passed; dashboard Vite build passed. One existing Starlette/httpx deprecation warning remains.
# Phase 10 control validation

- Complete Python regression after Phase 10 controls: 53 passed, 1 existing Starlette/httpx deprecation warning.
- Shadow-mode public advisory isolation, global/source suspension, authorized resume, rollback authorization and default deployment-gate blocking are covered by `tests/test_phase10_controls.py`.
- Deterministic event metrics and capacity calculations are covered by `tests/test_phase10_validation.py`.

