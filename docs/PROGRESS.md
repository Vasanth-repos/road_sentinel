# Progress

## 2026-12-12 — Milestone 1 implementation

- Initial environment inspection: Windows ARM64; Git available; Docker CLI available but daemon unavailable; Python was not yet available.
- Implemented FastAPI/Pydantic synthetic obstruction service, authenticated ingestion, in-memory repository, fake clock, advisory filtering, and focused tests.
- Added the engineering knowledge base under `docs/`.
- Test command attempted: `py -m pytest`.
- Result: blocked because no Python interpreter is installed. No test result is claimed.
- Docker fallback attempted and blocked because the Docker daemon is not running.

Acceptance remains pending until an ARM64-compatible Python environment is installed and the focused tests pass.

## 2026-12-12 — Phase 1 environment setup

- Confirmed ARM64 process architecture and user-provided Snapdragon X Plus target.
- Confirmed ARM64 Python 3.11.9 installation and created project `.venv` with Python 3.13.12.
- Installed the existing FastAPI, Pydantic, Uvicorn, pytest and httpx requirements only.
- Verified Git and Node.js; Docker daemon, ONNX Runtime and QNN runtime remain unavailable.
- Added `.env.example` and `docs/ENVIRONMENT.md` without replacing existing documentation.
- Fixed one pre-existing duplicate-key construction error in `app.py`.
- Focused result: 6 tests passed.
- No datasets, CCTV footage, GPS history or additional model downloads performed.

Phase 1 environment setup is complete. AI pipeline work remains paused pending approval.

## 2026-12-12 — Phase 2 backend foundation

- Added the modular `viashield/` backend package and retained `app.py` as the Uvicorn compatibility entry point.
- Added strict hazard observations, assurance decisions, in-memory repository protocol, lifecycle state machine, coverage gate, role authorization, request-size limit and privacy-preserving logging.
- Added versioned API endpoints, Swagger support, deterministic synthetic scenario generator and compatibility routes.
- Added backend architecture, API, assurance, lifecycle and test documentation.
- Phase 2 validation: 14 tests passed; live Uvicorn smoke check passed for `/health` and `/docs` on loopback.
- No models, datasets, CCTV footage, PostgreSQL/PostGIS, mobile app or public alerting added.

Phase 2 backend foundation is complete for review. Thresholds and safety behavior remain prototype-only and require independent validation before any deployment.

## 2026-12-13 — Phase 3 database and geospatial foundation

- Added SQLAlchemy/GeoAlchemy2 models for road segments, authorized sources, observations, hazards, safety decisions, coverage, static/regional advisories, lifecycle history and authority roles.
- Added Alembic configuration and initial PostGIS migration, plus ARM64 Docker Compose configuration.
- Added CRS-aware UTM projection geospatial association with distance, direction and ambiguity safeguards.
- Installed ARM64-compatible SQLAlchemy, Alembic, GeoAlchemy2, pure-Python Psycopg, Shapely, PyProj and NumPy.
- Validation: 17 tests passed; Python compilation passed; Compose configuration passed.
- Blocked: Docker Linux engine remains unavailable, so PostGIS startup, migration execution and persistence integration are not claimed.
- No large road datasets or model weights downloaded.

## 2026-12-13 — Phase 3 review fixes

- Added SQLAlchemy/PostGIS hazard repository selection through `VIASHIELD_STORAGE=postgres`.
- Added context-managed transaction handling, observation linkage, persisted decisions and lifecycle updates.
- Added fail-closed road-segment, region, regional-advisory, regional-coverage and static-advisory API routes.
- Added database check constraints and scoped migration downgrade behavior.
- Replaced deprecated Shapely transformation calls.
- Regression result: 18 tests passed, 1 HTTPX/Starlette deprecation warning.
- PostGIS integration remains unverified because Docker's Linux engine is unavailable.

## 2026-12-12 — Model research

- Reviewed official YOLOX, Qualcomm Yolo-X, ByteTrack, RF-DETR, ONNX Runtime CPU/QNN, RDD collection, and AI City access pages.
- Confirmed official checkpoint/model-page availability where documented; recorded separate weight-license uncertainty for YOLOX and ByteTrack-referenced weights.
- Confirmed CPU-first ONNX Runtime direction for Arm and separated QNN evaluation from the baseline.
- Added the detector interface, temporary tracking, obstruction reasoning, benchmark conditions, metrics, and licensing gate to `MODEL_RESEARCH.md`.
- No model, dataset, or raw footage downloaded. No AI implementation started; milestone order preserved.

## 2026-12-12 — Limited benchmark artifact download

- Downloaded official YOLOX Nano, Tiny, Small checkpoints and YOLOX-S ONNX into the ignored `models/` cache.
- Downloaded official Roboflow RF-DETR Nano safetensors plus configuration files.
- Downloaded the official Python 3.11.9 Windows ARM64 installer into ignored `setup/`; installation was completed during Phase 1 setup.
- Recorded exact URLs, sizes, SHA-256 hashes, and licensing cautions in `models/MODEL_MANIFEST.md`.
- Did not download datasets, CCTV footage, RDD collection weights, Qualcomm QNN binaries, or install packages. AI implementation and benchmarking remain deferred.

## 2026-12-13 — Phase 4 CPU AI baseline

- Verified ARM64 Python, ONNX Runtime CPU and ONNX model inspection.
- Added model-neutral detector types, letterbox preprocessing, ONNX runtime wrapper, YOLOX adapter, NMS and temporary camera-local tracker.
- Verified `models/yolox_s.onnx` inference on a synthetic frame.
- CPU benchmark: median 10528.12 ms, P95 10991.13 ms, 0.09498 FPS over 10 repetitions after 3 warmups.
- Accuracy metrics intentionally not measured: synthetic blank frames have no ground truth.
- QNN/NPU unavailable; no NPU result claimed. YOLOX Nano/Tiny and RF-DETR Nano not yet executed.
- CPU thread sweep: 4 threads was best in the small run at 8098.31 ms/frame and 0.12348 FPS; 8 threads was slower.
- Candidate execution check: no Windows ARM64 PyTorch distribution was available; YOLOX Nano/Tiny and RF-DETR Nano remain explicitly blocked and unbenchmarked.
- Full regression result after registry and benchmark changes: 25 tests passed, 1 warning.
