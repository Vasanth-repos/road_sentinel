# ViaShield MVP handoff

Milestone 1 is a loopback-only FastAPI service for synthetic stationary-vehicle obstruction events. It stores events in memory and publishes only verified events with known coverage and an unexpired validity window.

## Local setup

Use an ARM64 Python 3.11+ environment:

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
\.\.venv\Scripts\python -m pytest
\.\.venv\Scripts\python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Ingestion requires `X-Source-Token`. The synthetic default is `local-synthetic-source`; set `ROADSENTINEL_SOURCE_TOKEN` for deployment. No personal data, GPS history, vehicle identity, raw video, database, or public alerting is included.

The engineering knowledge base is in `docs/`. Historical report material remains under `references/` and cannot override `AGENTS.md`.

## Phase 2 backend

The modular backend is exposed through `app.py` and the `viashield/` package. It uses strict synthetic road-level observations, an in-memory repository, a rule-based Safety Assurance Engine, explicit lifecycle transitions, coverage states and role-protected verification/resolution.

```powershell
& '.\.venv\Scripts\python.exe' -m pytest tests
& '.\.venv\Scripts\python.exe' -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs` for Swagger UI. Set `VIASHIELD_SOURCE_TOKEN` and `VIASHIELD_ADMIN_TOKEN` in the environment for non-synthetic use. This phase does not include PostgreSQL/PostGIS, mobile clients, live CCTV, pretrained model execution or public alerts.

## Phase 3 database setup

After Docker Desktop's Linux engine is available:

```powershell
docker compose up -d postgis
& '.\.venv\Scripts\python.exe' -m alembic upgrade head
```

The current host has WSL 2 and a valid Compose file, but Docker's Linux daemon is not yet reachable. Do not claim database acceptance until `docker info`, container health, migration execution and persistence-after-restart tests pass.

## Phase 4 CPU baseline

ONNX Runtime CPU is installed for ARM64. Run the verified YOLOX-S baseline with:

```powershell
& '.\.venv\Scripts\python.exe' scripts\benchmark_models.py --model models\yolox_s.onnx --warmup 3 --repetitions 10 --output benchmark_results_yolox_s.json
& '.\.venv\Scripts\python.exe' -m pytest tests
```

The current benchmark is synthetic and unlabeled; it reports latency only. QNN/NPU is not available, and no model is selected for production.

Dataset candidates (check availability, license and privacy before downloading): https://huggingface.co/datasets/iisc-aim/BMD-45 ; https://idd.insaan.iiit.ac.in/ ; https://download.geofabrik.de/asia/india.html ; https://github.com/sekilab/RoadDamageDetector/ . Start with synthetic events; later collect authorized fixed-camera clips of normal traffic, stationary lane obstructions, legal parking, congestion, occlusion and poor lighting. Suggested initial engineering collection: 20–30 short clips for smoke tests, then 2–5 hours across multiple sites for initial evaluation; not sufficient evidence of production reliability. Annotate vehicle boxes, lane polygons, obstruction start/end, direction and ambiguous cases. Split by camera/site/day, not random adjacent frames. Keep raw footage local and access restricted.
