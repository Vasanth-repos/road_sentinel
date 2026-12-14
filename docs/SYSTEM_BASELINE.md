# System baseline

Baseline date: 2026-12-14  
Repository: `82ad68a4c88e3ef551d74a9deb7098f258b1da9b`

## Runtime

- Host target: Windows ARM64 Snapdragon X Plus.
- Python: 3.13.12 in `.venv`.
- FastAPI: 0.168.0; Pydantic: 2.14.4.
- SQLAlchemy: 2.1.10; Alembic: 1.20.1.
- ONNX Runtime: 1.24.4; OpenCV: 5.1.0.
- Node.js: 25.0.0; npm: 11.6.2; JDK: 17.0.12.
- Docker Linux engine: aarch64; PostGIS container uses explicit `linux/amd64` emulation because the selected official image tag has no native ARM64 manifest.

## Implemented baseline

- FastAPI backend, Safety Assurance Engine, lifecycle, coverage and synthetic fixtures.
- SQLAlchemy/PostGIS models and repository adapter; persistence acceptance remains open.
- ONNX Runtime CPU detector interface and camera-local temporary tracking.
- Android prototype and authority dashboard with synthetic/unavailable states.
- Privacy restrictions: no raw CCTV export, personal GPS history, ANPR, facial recognition or persistent vehicle identity.

## Measured evidence

- Python regression: 63 passed; one existing Starlette/httpx deprecation warning.
- PostGIS: container healthy, `pg_isready` accepted connections, PostGIS 3.4.3 reported.
- Dashboard and Android results are recorded in the existing audit and progress reports.
- Existing AI timings use synthetic input and do not establish detection accuracy or deployment suitability.

## Not established

Real-scene precision/recall, camera-hour false alerts, confidence intervals, QNN/NPU performance, native ARM64 PostGIS performance, field safety, public-road effectiveness and accident reduction remain unverified.
