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

For local PostGIS testing on Windows ARM64, the default compose file remains native-ARM64 intent and is blocked by the official image manifest. An explicit x86 emulation override is available for functional integration only: `docker compose -f docker-compose.yml -f docker-compose.local-x86-emulation.yml up -d postgis`. This is not a native ARM64 performance or deployment result.

## Phase 3 database setup

After Docker Desktop's Linux engine is available:

```powershell
docker compose up -d postgis
& '.\.venv\Scripts\python.exe' -m alembic upgrade head
```

The current host has WSL 2 and a valid Compose file. Docker/PostGIS health is verified through the explicit x86 emulation override, but do not claim database acceptance until Alembic revision persistence, repository operations and persistence-after-restart tests pass.

## Phase 5 local AI prototype

Phase 5 adds a local stationary-obstruction reasoning pipeline using the existing YOLOX-S ONNX/CPU detector interface, temporary camera-local tracking, calibrated road zones, elapsed-time motion and conservative traffic reasoning. Synthetic smoke execution:

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.run_synthetic_pipeline
& '.\.venv\Scripts\python.exe' -m pytest tests\test_phase5.py tests\test_ai_engine.py tests\test_ai_tracking.py -q
```

This remains an experimental prototype with no field validation, public warnings, live CCTV, identity recognition, speed estimation or automatic enforcement. See `docs/HAZARD_DETECTION_ENGINE.md` and `docs/KNOWN_LIMITATIONS.md`.

## Phase 6 Android prototype

The native Kotlin/Compose prototype is in `mobile_app/`. It includes onboarding, home, local safety map surface, advisory list/details, privacy/settings, minimal driving mode, Room metadata cache, Retrofit/OkHttp boundary and local simulation. It requests no background location permission and does not upload GPS coordinates. Build requires Android Studio/Gradle access:

```powershell
cd mobile_app
.\gradlew.bat assembleDebug
.\gradlew.bat testDebugUnitTest
```

The current machine has JDK 17, Android SDK, ADB and a project-local Gradle 8.9 wrapper. Debug APK and unit tests pass; no emulator or connected device is available, so device/UI acceptance is explicitly pending.

## Phase 7 authority dashboard

The React/TypeScript authority prototype is in `dashboard/`. It provides backend-authenticated overview, verification queue, MapLibre local road view, maintenance tasks, coverage, analytics and restricted audit views. It does not expose raw CCTV, vehicle identity, GPS history or frontend-only authorization.

```powershell
cd dashboard
npm.cmd install
npm.cmd run build
npm.cmd run dev -- --host 127.0.0.1
```

Run the backend separately on `127.0.0.1:8000`. Enter the configured `VIASHIELD_ADMIN_TOKEN` and an authorized role in the dashboard. Dashboard values are synthetic/in-memory unless PostGIS-backed APIs are available; no government adoption or production readiness is implied.

## Phase 8 anonymous speed feedback simulator

The software-only signboard module is in `signboard/` and the browser simulator is available from the dashboard at `?tab=Signboard%20simulator` after login. It uses deterministic synthetic speed measurements, verified speed-limit records, uncertainty-aware classification, target-attribution safeguards, allowlisted messages and blank safe states. It does not connect to radar hardware, enforce speed limits, identify vehicles or publish driver warnings.

```powershell
& '.\.venv\Scripts\python.exe' -m pytest tests\test_signboard.py -q
cd dashboard
npm.cmd run build
```

## Phase 9 end-to-end demo

The controlled integration runner is `scripts/run_phase9_demo.py`. It executes synthetic AI hazard ingestion, authorized verification, advisory publication, maintenance task update, authorized resolution/withdrawal and aggregate-only signboard analytics:

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.run_phase9_demo
```

Convenience scripts are in `scripts/`: `setup.ps1`, `start.ps1`, `stop.ps1`, `check_health.ps1`, `test.ps1`, `start_demo.ps1` and `reset_demo.ps1`. Reset only removes local `.demo` logs/PIDs; it does not reset a database.

Phase 9 is a development/hackathon prototype. Docker/PostGIS, real devices, radar, approved field footage, browser automation and public deployment remain blocked or deferred.

## Phase 10 controlled pilot readiness

Phase 10 adds software-side readiness controls only: backend-enforced shadow mode, scoped emergency stop, rollback metadata, mandatory deployment gates, deterministic validation helpers and field/laboratory/pilot protocols. Run the focused controls and validation tests with:

```powershell
& '.\.venv\Scripts\python.exe' -m pytest tests\test_phase10_controls.py tests\test_phase10_validation.py -q
```

The final readiness decision is **NO-GO for public deployment**. See `docs/DEPLOYMENT_READINESS.md` and `docs/PILOT_MASTER_PLAN.md`. No field data collection, hardware purchase, authority contact, public warning or external deployment is authorized by this phase.

## Phase 11 research and novelty validation

Phase 11 adds a verified-source evidence register, competitive/prior-art review, seven novelty-candidate assessments, a synthetic comparative benchmark and an assurance ablation runner. Execute:

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.run_phase11_experiments
& '.\.venv\Scripts\python.exe' -m pytest tests\test_phase11_research.py -q
```

The current results are synthetic fixture evidence only. No patentability, freedom-to-operate, world-first claim, publication acceptance or field safety claim is made. See `docs/NOVELTY_VALIDATION.md`, `docs/PATENT_FEASIBILITY.md` and `docs/RESEARCH_PAPER_DRAFT.md`.

## Phase 12 institutional collaboration preparation

Phase 12 adds official-source stakeholder and funding registers, authority mapping, academic/industry collaboration packages, executive brief, pilot proposal, permission/outreach drafts, RACI and risk documents, plus a local-only registry module. No organization has been contacted, no partnership or endorsement exists, and no application has been submitted. Run its focused tests with:

```powershell
& '.\.venv\Scripts\python.exe' -m pytest tests\test_collaboration_registry.py -q
```

## Phase 13 business and commercialization preparation

Phase 13 adds transparent India/Tamil Nadu market research, customer segments, illustrative TAM/SAM/SOM, business model canvas, product packages, revenue/pricing hypotheses, unit economics, procurement strategy, funding/company/IP risks, investor outline and ethical commercialization policy. The dependency-free financial model exports `business/financial_model.xlsx`, CSV and JSON outputs:

```powershell
& '.\.venv\Scripts\python.exe' -m scripts.run_financial_model
& '.\.venv\Scripts\python.exe' -m pytest tests\test_financial_model.py -q
```

All financial values are assumptions, not actual revenue, customers, pricing validation or market size. No company registration, tender, funding application, investor contact or financial commitment has occurred.

## Phase 4 CPU baseline

ONNX Runtime CPU is installed for ARM64. Run the verified YOLOX-S baseline with:

```powershell
& '.\.venv\Scripts\python.exe' scripts\benchmark_models.py --model models\yolox_s.onnx --warmup 3 --repetitions 10 --output benchmark_results_yolox_s.json
& '.\.venv\Scripts\python.exe' -m pytest tests
```

The current benchmark is synthetic and unlabeled; it reports latency only. QNN/NPU is not available, and no model is selected for production.

Dataset candidates (check availability, license and privacy before downloading): https://huggingface.co/datasets/iisc-aim/BMD-45 ; https://idd.insaan.iiit.ac.in/ ; https://download.geofabrik.de/asia/india.html ; https://github.com/sekilab/RoadDamageDetector/ . Start with synthetic events; later collect authorized fixed-camera clips of normal traffic, stationary lane obstructions, legal parking, congestion, occlusion and poor lighting. Suggested initial engineering collection: 20–30 short clips for smoke tests, then 2–5 hours across multiple sites for initial evaluation; not sufficient evidence of production reliability. Annotate vehicle boxes, lane polygons, obstruction start/end, direction and ambiguous cases. Split by camera/site/day, not random adjacent frames. Keep raw footage local and access restricted.
