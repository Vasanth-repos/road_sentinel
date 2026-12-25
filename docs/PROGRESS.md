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

- Added the modular `road_sentinel/` backend package and retained `app.py` as the Uvicorn compatibility entry point.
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

- Added SQLAlchemy/PostGIS hazard repository selection through `ROAD_SENTINEL_STORAGE=postgres` (renamed later from `VIASHIELD_STORAGE`).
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

## 2026-12-13 — Phase 5 local hazard reasoning prototype

- Added local recorded-video source abstraction with format validation, frame sampling, timestamps, graceful release and frame-quality/source-health assessment.
- Added versioned calibration and road-zone validation with active lanes, shoulder/legal-stop exclusions and road-contact point association.
- Added elapsed-time motion estimation, traffic-context classification and conservative stationary-obstruction reasoning.
- Added bounded camera-local pipeline orchestration using the existing detector/tracker interfaces.
- Added privacy-preserving road-level observation export; temporary track IDs and image data are not exported.
- Added deterministic synthetic scenarios and a local runner for stationary active-lane truck, moving traffic and shoulder stop.
- Tests and measured results must be recorded after the environment test run; no real-world accuracy claim is made.
- No datasets, raw footage, live streams, QNN assets or new model weights downloaded.
- Full regression result: 35 tests passed, 1 existing Starlette/httpx deprecation warning. Synthetic runner matched all three expected classifications; backend adapter integration accepted the observation as unverified and returned no advisory. Temporal confirmation, tracking-loss safety and duplicate suppression were also tested.
- Installed ARM64-compatible `opencv-python-headless==5.1.0.95` in the project venv after confirming the wheel target. Verified OpenCV 5.1.0 and ONNX Runtime providers `AzureExecutionProvider`/`CPUExecutionProvider`; QNN is unavailable.

## 2026-12-13 — Phase 6 Android prototype

- Added `mobile_app/` Kotlin/Compose native project with MVVM/StateFlow, onboarding, home, map surface, advisory list/details, privacy/settings and minimal simulation driving mode.
- Added Room advisory metadata cache and Retrofit/OkHttp backend boundary; the app never sends exact GPS coordinates and does not declare background location.
- Added local relevance policy for verification, expiry, accuracy, road and direction checks, plus explicit unknown/limited coverage messaging.
- Environment: JDK 17, Android SDK platforms 34–37 and ADB available; project-local Gradle 8.9 wrapper was generated. `assembleDebug` and `testDebugUnitTest` succeeded; 4 Android unit tests passed and the APK is 12,489,990 bytes. Regional sync now parses backend advisory metadata into Room, foreground location lifecycle and local TTS safeguards are implemented. No emulator or connected device, so device/UI acceptance remains incomplete.

## 2026-12-13 — Phase 7 authority dashboard prototype

- Added role-protected dashboard summary, verification queue, maintenance task and restricted audit endpoints without bypassing Safety Assurance Engine or lifecycle rules.
- Added React/TypeScript/Vite dashboard with MapLibre local road layer, overview metrics, queue, maintenance, coverage, analytics and audit views with explicit unavailable/synthetic states.
- Added strict API response validation, in-memory credentials, no raw CCTV/GPS/identity data, and backend authorization checks.
- Backend regression: 38 tests passed; frontend `npm run build` passed; Vite/FastAPI loopback smoke checks returned 200.
- Dashboard npm audit reported 8 vulnerabilities; no force upgrade applied. Browser automation, PostGIS-backed data, persistent tasks/audit and production performance remain unvalidated.

## 2026-12-13 — Phase 8 anonymous speed feedback simulator

- Added validated measurement, verified speed-limit, uncertainty-aware compliance, target-attribution, allowlisted signboard decision and hardware-neutral display-controller modules.
- Added deterministic synthetic traffic simulator and tests for within-limit uncertainty, overspeed warning, multiple targets, stale input, missing limit and safe controller state.
- Added dashboard browser simulator with separate roadside display and developer controls for speed, limit, uncertainty, target count, calibration, sensor/network health, age and day/night brightness.
- Research documented using MoRTH/IRC sources. No hardware, radar, legal enforcement, public-road deployment or regulatory compliance claim.
- Signboard tests: 6 passed; dashboard Vitest: 4 passed; full backend regression: 44 passed; dashboard build passed.

## 2026-12-13 — Phase 9 integration and hackathon demo

- Added aggregate-only signboard analytics API and dashboard speed summary; no individual speed records are accepted.
- Fixed authorized verification assurance reevaluation so a current verified hazard can become eligible without being falsely marked duplicate.
- Added deterministic `scripts/run_phase9_demo.py` covering AI candidate → backend → verification → advisory → maintenance → resolution withdrawal → speed aggregate flow.
- Added reproducible setup/start/stop/health/test/demo/reset PowerShell scripts and unified demo environment examples.
- Phase 9 results: 46 Python tests passed; signboard 6/6; dashboard Vitest 4/4; Android unit tests 4/4; dashboard production build passed; E2E demo completed with advisory count 1→0 and aggregate counts 1/1/1.
- Added status matrix, traceability, architecture, safety case, privacy/security audit, risk, cost and pilot-readiness documentation. No production deployment claim.

## 2026-12-13 — Phase 10 controlled pilot readiness

- Added backend-enforced shadow-mode advisory isolation, scoped global/region/source emergency stop, authorized resume, model/configuration rollback metadata and ten mandatory deployment gates defaulting to `not_started`.
- Added deterministic event metrics and capacity-estimate helpers with focused tests; no scale or safety effectiveness claim is made.
- Added laboratory, calibration, ground-truth, field evaluation, human-factors, privacy, threat, failure-analysis, production architecture, operations, model governance, cost, stakeholder and readiness documents.
- Regulatory review records authoritative MoRTH, NHAI, IRC and MeitY sources while marking site permission and legal interpretation unresolved.
- Focused Phase 10 result: 17 tests passed, 1 existing Starlette/httpx deprecation warning.
- Final readiness: NO-GO for public deployment. Real field validation, hardware, independent reviewers, permissions and production security remain blocked.

## 2026-12-13 — Phase 11 research preparation

- Audited the implemented architecture and classified research evidence separately from proposed or field-unvalidated behavior.
- Added verified-source literature register in `research/evidence/research_evidence.json`, structured literature method, system comparison, gap analysis, N01–N07 novelty assessment, patent/prior-art register, IP/licensing strategy and research ethics documents.
- Added deterministic synthetic comparative and assurance-ablation runner: `scripts/run_phase11_experiments.py`.
- Actual synthetic result over 11 non-duplicate fixtures: direct confidence publication precision 0.10 (TP 1, FP 9); full Safety Assurance Engine precision 1.00 (TP 1, FP 0). This is not field evidence.
- Actual ablation result: removing verification produced 3 false positives versus 0 in the full fixture; other removed checks produced 1 false positive. Results are fixture-specific.
- Phase 11 research tests: 2 passed; full Python regression after research changes: 55 passed, 1 existing Starlette/httpx warning. Research evidence JSON parsed successfully.
- No patent filing, public publication, external stakeholder contact, restricted dataset download or public deployment performed.

## 2026-12-13 — Phase 12 collaboration preparation

- Researched official stakeholder/ecosystem sources for NHAI, MoRTH, Tamil Nadu highways/maintenance portals, IIT Madras CoERS/Urban Transport, iTNT Hub, Startup India, MeitY Startup Hub and Atal Innovation Mission.
- Added local machine-readable stakeholder and funding registers using institutional URLs only; no private personal contacts were collected.
- Added local-only collaboration registry with duplicate protection, status/permission/follow-up tracking, persistence and export tests. It is not exposed through public Road Sentinel APIs.
- Added institutional portfolio, executive brief, pilot proposal/packages, permission and outreach drafts, meeting framework, agreement/data governance drafts, RACI, budget, risks and 90-day roadmap.
- No organization contacted, application submitted, partnership claimed, hardware purchased or infrastructure accessed.
- Phase 12 focused registry tests must be run before milestone closure; collaboration remains awaiting user approval.

## 2026-12-13 — Phase 13 business preparation

- Audited product/commercial readiness: prototype and synthetic software evidence are available; field validation, customer demand, procurement eligibility, licensing clearance and production deployment remain pending.
- Researched official market/procurement sources including NHAI ATMS, World Bank road-safety context, CPPP, GeM and Tamil Nadu e-procurement guidance. No Road Sentinel-specific market size, customer count, pricing or willingness-to-pay was invented.
- Added market/customer segmentation, ICP, illustrative TAM/SAM/SOM, business canvas, product packaging, revenue/pricing, cost/unit economics, procurement, GTM, pilot conversion, ROI, funding, company/IP, contracts/SLOs, investor and ethical-commercialization documents.
- Added dependency-free financial model with CSV, JSON and editable XLSX export; default model outputs are explicitly illustrative: TAM example ₹180,000,000, SAM example ₹18,000,000, SOM example ₹1,800,000 and break-even example 30 sites.
- Financial model tests: 3 passed. Full regression after Phase 13 changes must be rerun before milestone closure.
- No company registered, tender/funding application submitted, investor/customer contacted, contract signed or financial commitment made.

## 2026-12-13 — Audit remediation

- Fixed YOLOX ONNX score decoding: the export already applies sigmoid to objectness/class scores, so the adapter no longer applies sigmoid twice.
- Added blank-frame regression coverage and fail-closed environment validation for non-synthetic placeholder credentials and implicit Postgres URLs.
- Focused result: 9 tests passed. Repeat YOLOX-S CPU benchmark returned zero blank-frame detections, 84.83 ms median, 88.98 ms P95 and 11.79 FPS; accuracy remains unmeasured.
- Remaining blockers: Docker/PostGIS, Android Gradle/device validation, registry dependency advisory service, ground-truth AI evaluation, model-weight licensing and deployment approval gates.

## 2026-12-13 — Chennai data pack

- Downloaded public GCC GIS road geometry (2,000 queried features) and GCC ward boundaries (200 polygons) as local WGS84 GeoJSON for map display, ward/zone segmentation and future road association.
- Downloaded the official Tamil Nadu road-and-transport statistical handbook PDF and added only aggregate Chennai/Thiruvallur accident figures; no person-level accident records were collected.
- Added source, provenance, reuse-permission and asset-availability registers. Exact Chennai CCTV counts/locations and digital-board inventory remain unverified and are not fabricated.
- Existing local YOLOX Nano/Tiny/Small and RF-DETR Nano artifacts remain benchmark-only; no new restricted datasets or raw video was downloaded.

## 2026-12-13 — Local PostGIS startup

- Docker Desktop Linux engine is running on the Snapdragon laptop; `postgis/postgis:16-3.4` is started through the explicit `docker-compose.local-x86-emulation.yml` override because the official tag has no native Linux ARM64 manifest.
- Container health passed, `pg_isready` accepted connections, and PostGIS `3.4.3` was verified inside the container.
- Host Alembic remains unavailable because Windows ARM64 has no compatible `psycopg-binary` wheel. A temporary ARM64 Python runner can connect to PostGIS and create the project schema, but Alembic revision persistence still needs a clean reproducible verification.

## 2026-12-14 — Blocker remediation follow-up

- Android `testDebugUnitTest --no-daemon` completed successfully in the elevated environment; device/UI validation remains pending because no device is attached.
- Dashboard dependencies updated to patched MapLibre GL and Zod releases. Dashboard tests and production build pass, and `npm audit --omit=dev` reports 0 vulnerabilities.
- PostGIS container is healthy with a verified extension and project tables now present; Alembic revision-table persistence and repository operations across restart remain open.

## 2026-12-14 — Blocker remediation follow-up

- Relaunched Docker Desktop and confirmed the ARM64 Linux engine is available.
- Started the documented x86-emulation PostGIS override; the container is healthy, accepts connections, and reports PostGIS 3.4.3.
- Removed temporary migration runner and isolated diagnostic databases after testing; the main Road Sentinel database was left running.
- Python regression suite: 63 passed with one existing Starlette/httpx deprecation warning. Python compilation and `git diff --check` passed.
- Remaining database blocker: Alembic reports the revision upgrade but does not leave an `alembic_version` table in a clean test database; repository persistence and restart acceptance remain open.

## 2026-12-14 — Phase 15 readiness gate

- Established an evidence-based baseline in `docs/SYSTEM_BASELINE.md` and a controlled improvement plan in `docs/CONTINUOUS_IMPROVEMENT_PLAN.md`.
- Phase 15 optimization is blocked by unresolved migration persistence, production authentication controls, ground-truth AI evaluation, model-weight licensing and device/field validation findings.
- No automatic learning, threshold change, model promotion or unsupported performance claim was made.

## 2026-12-14 — Stage 16.1 database remediation

- Reproduced the migration defect in a fresh disposable database: the prior online connection scope rolled back the migration at close, leaving no tables or `alembic_version` despite exit code 0.
- Fixed `migrations/env.py` to use an explicit committed transaction scope.
- Reproduced and fixed two repository defects: parent/child flush ordering in `add`, and missing shared `session_scope` import in read/duplicate paths.
- Isolated verification passed: 14 public tables, `alembic_version=0001_initial`, repository add/get/list/duplicate checks, and persisted hazard/revision records after a PostGIS container restart.
- Disposable runner and test databases were removed; the main Road Sentinel database and volume were not deleted or modified.

## 2026-12-14 — Stage 16.2 security remediation

- Added constant-time source/admin token comparison, explicit non-credentialed local CORS allowlist, wildcard-origin rejection and security response headers.
- Added regression tests for approved/unapproved origins, headers and fail-closed configuration.
- Security remains partial: static synthetic tokens, persistent revocation/replay state, region authorization, production TLS, device runtime security and external dependency audits remain open.

## 2026-12-14 — Stage 16.3 persistent integration

- Added fail-closed database readiness probing and persisted Safety Assurance decision reconstruction.
- Verified an isolated PostgreSQL/PostGIS API workflow: authenticated ingestion, duplicate rejection, persisted hazard retrieval, authorized verification, advisory eligibility, authorized resolution and advisory withdrawal.
- Verified the resulting hazard, migration revision and lifecycle history after a PostGIS container restart from a separate database process.
- Stage remains partially verified because dashboard maintenance/audit state is in-memory, regional advisory generation is incomplete, AI-to-backend requires approved media/licensing, Android runtime is untested and region authorization remains open.

## 2026-12-14 — Stage 16.3 E2E data-flow remediation

- Enforced persisted source-to-road authorization before ingestion.
- Fixed persisted lifecycle history reconstruction and ensured every missing transition is written exactly once during repository updates.
- Latest isolated E2E result: authenticated ingest 201, duplicate 409, unverified advisory withheld, authorized verification enabled one advisory, authorized resolution withdrew it, and four lifecycle rows survived PostGIS restart.
- Python regression result after fixes: 68 passed, 1 existing Starlette/httpx warning.

## 2026-12-20 — Stages 17.1–17.4 rural speed demonstration

- Open [Rural speeds](http://127.0.0.1:5173/?tab=Rural%20speeds) with the local in-memory API as a traffic authority operator, safety analyst or system administrator. Select Play 9 scenes or change one measurement. Resample after expiry.
- Compare upstream, board and crossing distributions. Switch between sustained slowdown, rebound and missing crossing data. These are seeded independent batches. No field or crash reduction claim is supported.
- Edge checks covered all nine presets, both alternate crossing scenarios and widths of 390 and 1440 pixels. Dashboard build passed.
- From the project root, run `python -m pytest tests/test_signboard.py tests/test_corridor.py tests/test_dashboard.py tests/test_video_demo.py -q` in the project environment. 33 passed with one Starlette deprecation warning. In dashboard run `npm test -- src/signboardDecision.test.ts` for the four passing client checks.
- No Android synchronization, external warning, physical board or radar connection. Network loss is a simulated input. The browser still needs the local API.

## 2026-12-20 — Stage 17.5 Android village preview

- Run Start-Road-Sentinel.bat with the updated in-memory API. From mobile_app run `adb install -r app/build/outputs/apk/debug/app-debug.apk` and `adb reverse tcp:8000 tcp:8000`. Enable simulation and open Driving mode → Village crossing / USB speed demo. Start the approach and resample an eastbound warning in Rural speeds before the board.
- The debug screen polls the latest local simulator decision while foregrounded before the simulated 300 m board. The crossing is at 500 m. Only a synthetic warning duration, route and direction cross the bridge. No speed, GPS, public advisory or system notification is involved.
- 23 corridor and signboard tests passed with one Starlette deprecation warning. Debug APK built. Six driving tests and one privacy test passed. Local HTTP preview dropped from 1794 ms to zero after three seconds. Physical USB validation pending because ADB listed no devices.

## SSDLC review — 25 December 2026

Added a repository guide and verified all 32 relative links. PostgreSQL configuration now requires an explicit credential and publishes to loopback. Demo credentials require a local peer, custom authority credentials have a server-assigned role, and the API enforces its byte limit on streamed requests. Verified 42 related tests and the synthetic ingest-to-resolution workflow. Compose configuration checks confirmed loopback binding and rejection of a missing password. Existing database containers were not redeployed. The Starlette test-client deprecation warning remains.
