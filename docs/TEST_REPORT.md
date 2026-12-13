# Phase 2 Test Report

Command:

```powershell
& '.\.venv\Scripts\python.exe' -m pytest tests
```

Result on 2026-12-12: **14 passed, 1 warning** in 1.03 seconds.

Coverage includes the legacy Milestone 1 contract, versioned health/readiness, Swagger availability through the FastAPI test client, valid and invalid observations, unauthorized sources, duplicate submissions including concurrent submissions, expiry, low confidence, unknown coverage, unhealthy sources, invalid direction/coordinates, forbidden personal fields, lifecycle verification/resolution, and advisory suppression.

The warning is Starlette's deprecation notice for its current HTTPX TestClient integration. It does not fail the tests and no dependency change was made during this phase.

The live server smoke check started Uvicorn on `127.0.0.1:8765`; `/health` returned 200 and `/docs` returned 200. It was stopped after verification.
