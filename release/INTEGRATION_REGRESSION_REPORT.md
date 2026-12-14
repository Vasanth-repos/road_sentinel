# Integration regression report

Command: `.venv\Scripts\python.exe -m pytest -q`

Result after Stage 16.3 changes: **67 passed, 1 existing Starlette/httpx warning**. The isolated PostGIS workflow also passed after correcting the expected persisted decision count. Dashboard, Android and AI results remain recorded in the earlier release reports; no new real-data AI result was fabricated.
