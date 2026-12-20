# Road Sentinel

Road Sentinel is a road hazard prevention prototype. The local demo uses synthetic events and an offline map. Legacy `VIASHIELD_*` environment variables remain accepted as fallbacks for `ROAD_SENTINEL_*`.

## 1. Theme and problem

**Theme: Safer Speeds on Rural Roads and Highways.** In 2024, India recorded **487,707 reported crashes** and **177,175 fatalities** (MoRTH, *Road Accidents in India 2024*, as cited in the pitch deck). Rural areas accounted for **70.8%** of road deaths, over-speeding was linked to roughly **70%** of crashes, and National Highways carried **36.6%** of deaths on about **31%** of accidents. Global WHO research further associates a **1% higher mean speed** with approximately **4% higher fatal crash risk**.

**Who is at risk and where:**

- **Two-wheeler riders** (`45.1%` of National Highway road deaths in 2024) — vulnerable to sudden braking and unexpected obstacles.
- **Pedestrians** (`17.6%` of National Highway road deaths in 2024) — exposed to fast-moving traffic near village and school crossings.
- **Heavy vehicle drivers** — affected by stopped vehicles, narrow stretches, and limited sightlines.
- **High-risk conditions:** high speed, night driving, fog/glare/dust, blind bends, narrow roads, village & school crossings, and temporary work zones.

**Everyday road hazards (deck scope):** (1) overspeeding, (2) roadside truck parking, (3) encroachment / narrow road, (4) unsafe pedestrian crossings, (5) wrong-way driving, (6) blind curves, (7) potholes and roadworks, and (8) waterlogging.

**Illustrative Tamil Nadu incidents cited in the deck:**

- **24 May 2025 — Tindivanam, Tamil Nadu:** bus collided with a stationary water tanker; driver died and over 20 were injured; police alleged missing proper warning signs.
- **22 May 2025 — Sengipatti, Thanjavur:** van and government bus collided on a highway affected by a road and traffic diversion; 5 lives lost and 8 injured.

*Current prototype focus:* stationary active-lane vehicle obstructions, camera coverage visibility, closed-loop resolution, and simulated rural-approach speed feedback. Other hazard classes remain future phases requiring approved datasets and validation.

## 2. Solution overview

Road Sentinel is a **privacy-first, reliability-driven** preventive road safety prototype built on existing authorized infrastructure (cameras, digital signboards, road maps, and aggregate records).

- **Traffic operators** verify or reject suspected hazards before any warning is eligible.
- **Maintenance coordinators** track inspection and clearance tasks through verified closure.
- **Safety analysts** review aggregate hazard, coverage, and speed-outcome trends.
- **Road users** are served through advance warnings (approved roadside digital signboards in the target system, and an optional on-device companion preview in the prototype) without collecting personal travel histories.

**Privacy First · Reliability First · Prevention First.** Missing coverage never means a road is clear, and an expired alert never means a hazard is resolved.

| Existing approach | Road Sentinel |
| --- | --- |
| Traffic monitoring and post-crash enforcement | Prevention-first interventions |
| Identifies vehicles / people | Anonymous road-level intelligence |
| Sends raw alerts | Verifies via Safety Assurance Engine, then alerts |
| Shows monitored feeds only | Also surfaces blind spots (`unknown ≠ safe`) |
| Uploads user location | On-device location matching (no GPS history uploaded) |
| Manages isolated incidents | Closed-loop verified hazard resolution |
| Standalone monitoring systems | Connected detection, assurance, warning & review layer |

## 3. How it works

### Architecture flow (6 stages)

1. **Authorized inputs** — existing CCTV (recorded sample footage in the prototype), road maps, and aggregate accident records.
2. **Hazard detection** — local AI and context-aware reasoning (`YOLOX` ONNX + `ByteTrack`, lane zones, stationary duration, traffic context).
3. **Privacy protection** — only anonymous road-level metadata leaves the local processor; no faces, plates, or personal travel histories.
4. **Secure road database** — stores road segments, coverage states, lifecycle history, and safety decisions (in-memory demo by default; PostgreSQL/PostGIS schema implemented for database mode).
5. **Preventive warnings** — voice alerts in Android demo preview, virtual digital signboard simulator, and authority dashboard (*no live public alerts during development*).
6. **Closed-loop hazard resolution** — `Investigate → Resolve → Verify → Update`; authorized verification is required before withdrawing an unresolved hazard.

**Safety Assurance gate:** `Hazard detected → Enough evidence? → Yes: Warn / No: Recheck` (confidence score alone can never publish an alert).

### Stack & four-phase rollout

- **Stack:** Python, OpenCV, FastAPI, PostgreSQL / PostGIS, ONNX Runtime, HTTPS + role-based access (RBAC), React + Leaflet dashboard, OpenStreetMap, and Kotlin / Compose / Room / TTS Android prototype.
- **Rollout phases:** (1) approved recorded-data prototype → (2) shadow testing without public alerts → (3) controlled authorized pilot → (4) scale only after safety and privacy validation.
- **Key blockers before pilot:** camera permission, verified road data, and production integration.
- **Evaluation parameters (target framework, not yet field-measured):** overspeeding events per 1,000 observed vehicles, validated near-miss conflicts per 1,000 vehicles, precision/recall/false alerts, end-to-end latency & distraction, and exposure-adjusted crash rates against a comparison corridor.

## 4. Setup and run

From the repository root in Windows PowerShell, use Python 3.13 and Node.js with npm. The local demo needs neither Docker nor camera hardware.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
npm.cmd ci --prefix dashboard
.\Start-Road-Sentinel.bat
```

Open the [authority console](http://127.0.0.1:5173/) using the configured `ROAD_SENTINEL_ADMIN_TOKEN` (or legacy `VIASHIELD_ADMIN_TOKEN`) and the `traffic_authority_operator` role. For **local synthetic loopback demo only**, the default token in [config/demo.env.example](config/demo.env.example) and [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md) is `local-synthetic-admin` (replace it with a strong environment variable before any non-synthetic use). Check [API readiness](http://127.0.0.1:8000/ready) if the dashboard cannot connect. For manual startup, follow the Phase 2 and Phase 7 instructions below.

Select **Map monitoring** or view the map on **Overview**. By default, the map opens zoomed to **Chennai, Thiruvallur, Kanchipuram, and Chengalpattu** using online OpenStreetMap tiles (all India roads and districts at zoom `4–19`), with **All India** in the toolbar to zoom out to the entire country. Use the layer control to switch to **Offline (India states + 4 districts)** when offline (`dashboard/public/india-states.geojson` and `dashboard/public/districts/`). **My location** requests one browser location fix. The demo works without granting permission.

### Sample video to Android Driving Mode

Use this stationary-vehicle demonstration while parked. It requires the local `models/yolox_s.onnx` listed in the [model manifest](models/MODEL_MANIFEST.md), the in-memory backend and an authorized, anonymized 12–60 second MP4 or WebM from a fixed viewpoint. The road and direction are always simulated as Anna Salai eastbound. Do not use the result as travel guidance.

1. Start the updated backend and dashboard. Open [Video demo](http://127.0.0.1:5173/?tab=Video%20demo) as a traffic authority operator. The console samples three frames per second of footage and sends JPEG frames only to the loopback API. The API does not save these frames. Replay speed depends on CPU inference time.
2. Connect one USB-debugging Android phone. From the repository root run the commands below. The reverse tunnel must be restored after reconnecting USB.

   ```powershell
   Push-Location mobile_app
   .\gradlew.bat :app:assembleDebug
   adb install -r app\build\outputs\apk\debug\app-debug.apk
   adb reverse tcp:8000 tcp:8000
   Pop-Location
   ```

3. On the debug app, enable synthetic simulation, select **Start driving mode** and **Video demo · Connect via USB**. Keep the app visible. This foreground view polls for demo metadata every 1.5 seconds. It sends no GPS and does not use background push notifications.
4. Choose the clip. For an exact match from the local `.demo/RoadSentinel_AI/videos/` folder, select **Near lane** for the night sample or **Towards camera**, **Away from camera** or **Overpass** for the underpass sample. Otherwise click four corners in perimeter order. Check that the shading excludes parking areas and signal stops. Select **Analyze video**. The backend checks vehicle detections, tracking, stationary duration, lane membership, traffic context and image quality. A frozen or degraded frame stops the replay.
5. Independently review any candidate before selecting **Verify obstruction for demo**. Only a verified eligible sample can appear on the phone. The event expires two minutes after detection. **Stop and reset** withdraws the sample. Only one replay session is supported. This feed is isolated from the regular advisory API and crash history.

### Crash history

The [local map](http://127.0.0.1:5173/?tab=Map%20monitoring) and Android history cards use [shared records](dashboard/src/history/accident-history.json). MoRTH Appendix I (PDF page 14) lists TN-101 and TN-102 by name and fatalities in 2014. The labels retain the historical district and road number. Coordinates represent the nearest named OpenStreetMap localities, with no claim of exact crash positions. Tamil Nadu Table 5(A) (PDF page 13) provides provisional all-road district totals for January–June 2025. Keep both datasets out of live advisories and proximity alerts. Android route obstacles require explicit simulation selection.

The archive's YOLOX-S checkpoint matched the project's existing PyTorch file by SHA-256. The demo uses the existing ONNX detector and adapts the archive's ByteTrack code with NumPy for CPU association. Tracking IDs stay in memory within one replay. Only the operator sees vehicle boxes. Weak matches can maintain a track but reset stationary evidence. The local clips are excluded from Git. Check permissions before sharing them.

Run `python -m pytest tests/test_video_demo.py tests/test_ai_tracking.py tests/test_phase5.py -q` in the project environment. The verified alert test uses injected truck detections. Browser checks on sample footage do not establish accuracy or physical phone delivery.

## 5. Data or components

| Input | Purpose and limits |
| --- | --- |
| Synthetic detection frames and calibration | Repeatable stopped-truck scenario. No real CCTV footage or trained-model inference is needed for this test. |
| [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · ODbL & DataMeet | Online OpenStreetMap tiles provide all-India roads and districts; the default view opens zoomed to **Chennai, Chengalpattu, Thiruvallur, and Kanchipuram**. Offline fallback uses `dashboard/public/india-states.geojson` (simplified DataMeet state boundaries, pre-2019 names) and generated 4-district files in `dashboard/public/districts/`. See the [data inventory](data/chennai/README.md) and [export script](scripts/export_district_map.py). |
| Synthetic speed outcomes | Aggregate counts for within-limit, above-limit and uncertain readings. No individual speed history. |
| Deck reference datasets *(proposed candidates — not bundled in Git)* | Vehicles: `BMD-45` · Indian roads: `India Driving Dataset (IDD)` · Road damage: `RDD2022` · Construction: `ROADWork` · Crash / weather: `MoRTH` / `Open-Meteo`. Availability, licenses, and privacy review required before any download. |

## 6. Results

On **20 December 2026**, **`95` Python tests**, **`9` dashboard Vitest tests (`3` files)**, the dashboard production build (`tsc -b && vite build`), and Android `:app:testDebugUnitTest :app:assembleDebug` all passed. The Phase 9 end-to-end demo completed cleanly (`ingest 201` → `verify 200`, `eligible: true` → advisory count `1 → 0` after authorized resolution; `3` aggregate speed counts: `1` within / `1` above / `1` uncertain; privacy flags all `false`). Unauthenticated dashboard requests returned `HTTP 403`.

**Where it fails / current limits:** These checks use synthetic fixtures and in-memory storage; they do not establish real-world model accuracy, latency on edge hardware, or crash reduction. PostgreSQL/PostGIS persistence, live CCTV/radar feeds, automated Chrome visual checks, and physical phone installation of the very latest logo build were not exercised in the 20 December automated test run. See [Road Sentinel end-to-end check — 20 December 2026](#road-sentinel-end-to-end-check--20-december-2026).

## 7. Demo and pitch links

- **Pitch deck (Google Drive — Link 1)** — [Road Sentinel PPT](https://drive.google.com/file/d/1cKmLjqyEU2P7IUMMzKquS8iuivJM2sjr/view?usp=sharing)
- **Pitch deck (Google Drive — Link 2)** — [Road Sentinel PPT (Drive link)](https://drive.google.com/file/d/1CInXCj2NDjZi9i0zx5s4DYAAg3HOUtQc/view?usp=drive_link)
- **Pitch deck (Canva)** — [RoadSentinel presentation on Canva](https://www.canva.com/d/bERp6bueupD31pY)
- **Demo video** — No recording link supplied yet. Follow the [five-minute demo script](docs/HACKATHON_DEMO_SCRIPT.md) alongside the Phase 9 test instructions below.

## 8. Team

| Member | Role | Responsibilities |
| --- | --- | --- |
| **Tharunprasath S** | Team Lead & Developer | Project Architecture · Backend Development · System Integration |
| **Vasanthabalan B** | ML Engineer & Analyst | Machine Learning Model · Data Analysis · Performance Testing |
| **Sudharsan S** | Frontend Developer | Web & Mobile App · UI/UX Design · User Experience |
| **Sudhashini S** | DevOps & Researcher | Deployment & Hosting · Documentation · Research & Insights |

---

## Engineering reference

The engineering knowledge base is in `docs/`. Historical report material remains under `references/` and cannot override `AGENTS.md`.

## Phase 2 backend

The modular backend is exposed through `app.py` and the `road_sentinel/` package. It uses strict synthetic road-level observations, an in-memory repository, a rule-based Safety Assurance Engine, explicit lifecycle transitions, coverage states and role-protected verification/resolution.

```powershell
& '.\.venv\Scripts\python.exe' -m pytest tests
& '.\.venv\Scripts\python.exe' -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/docs` for Swagger UI. Set `ROAD_SENTINEL_SOURCE_TOKEN` and `ROAD_SENTINEL_ADMIN_TOKEN` in the environment for non-synthetic use. This phase does not include PostgreSQL/PostGIS, mobile clients, live CCTV, pretrained model execution or public alerts.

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

The native Kotlin/Compose prototype is in `mobile_app/`. It includes onboarding, home, local safety map surface, advisory list/details, privacy/settings, Room metadata cache, Retrofit/OkHttp boundary, and a **Driving Mode** that opens straight into the offline Chennai map with foreground-only on-device GPS dot (last-known fix + GPS/Network updates while open) and Android `TextToSpeech` voice alerts for upcoming simulated hazards (with Mute/Speak controls). It requests no background location permission and does not upload GPS coordinates. Build requires Android Studio/Gradle access:

```powershell
cd mobile_app
.\gradlew.bat assembleDebug
.\gradlew.bat testDebugUnitTest
```

The current machine has JDK 17, Android SDK, ADB and a project-local Gradle 8.9 wrapper. Debug APK and unit tests pass; no emulator or connected device is available, so device/UI acceptance is explicitly pending.

## Phase 7 authority dashboard

The React/TypeScript authority prototype is in `dashboard/`. It provides a backend-authenticated overview, verification queue, Leaflet map, maintenance tasks, coverage, analytics and restricted audit views. The map reads local district files from `dashboard/public/districts/`. Each district has 12 simulated road locations. Every 30 seconds one location per district starts a new scenario. Each report progresses from reported to under review to inspection requested over six minutes. Rotation does not confirm resolution or change backend counts. Commute and night scenarios use Indian Standard Time.

```powershell
cd dashboard
npm.cmd install
npm.cmd run build
npm.cmd run dev -- --host 127.0.0.1
```

Run the backend separately on `127.0.0.1:8000`. Enter the configured `ROAD_SENTINEL_ADMIN_TOKEN` and an authorized role in the dashboard. Dashboard values are synthetic/in-memory unless PostGIS-backed APIs are available; no government adoption or production readiness is implied.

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

### Road Sentinel end-to-end check — 20 December 2026

Summary of changes completed on 20 December 2026:

- **Package & config rename:** renamed `viashield/` → `road_sentinel/` and primary env keys to `ROAD_SENTINEL_*` (with backward-compatible `VIASHIELD_*` fallbacks verified by tests); updated active docs, audit files, and research evidence JSON.
- **Dashboard map (online India + offline 4-district atlas):** added online OpenStreetMap tiles for all-India roads and districts, simplified offline [india-states.geojson](dashboard/public/india-states.geojson) (`36` states/UTs, DataMeet, pre-2019 boundaries), **All India** toolbar button, single-row toolbar alignment fix in `dashboard/src/mapLabels.css`, and default zoom set to **Chennai, Thiruvallur, Kanchipuram, and Chengalpattu** (`fourDistrictBounds`). Verified all `335` district detail JSON cells (`0` missing, `0` corrupt, `0` empty; `1` unreferenced orphan tile `1595-245.json`).
- **Dashboard Driving Mode & past hazards:** added public `Driving mode` tab (`dashboard/src/DrivingMode.tsx`) with 3 Chennai demo corridors, optional in-tab GPS, strict **500 m** hazard alert window with browser `speechSynthesis` alerts, toggleable 2014 MoRTH black-spot pins (`TN-101`, `TN-102`), and simulated past-lifecycle records showing resolved vs expired states.
- **Black-spot panel copy:** replaced `"Current status unknown. No live warning."` in `dashboard/src/MapPanel.tsx` with a safety-review priority prompt.
- **Local dev token prefill:** added gitignored `dashboard/.env.local` support (`VITE_DEMO_ADMIN_TOKEN`) gated to `import.meta.env.DEV` only so zero credentials are embedded in production builds (`dist/`).
- **Android APK polish & Driving Mode:** upgraded `mobile_app/` so Driving Mode opens immediately on the offline Chennai map with foreground-only on-device GPS dot (`LocationSession.kt`), **500 m** `ALERT_WINDOW_METERS` voice alert window (`DemoRoute.kt`, `RoutePreview.kt`), and polished bordered Material 3 cards/buttons across Home, Map, Settings, Crash History, and Village Preview.

| Check | Observed result |
| --- | --- |
| Python regression (`pytest tests -q --tb=short`) | `95` passed, `2` warnings (Starlette `TestClient` deprecation and `.pytest_cache` permissions) in `4.82s`. |
| Phase 9 E2E demo (`scripts.run_phase9_demo`) | Ingest `201`, verify `200` (`eligible: true`), advisories `1 → 0`, maintenance `awaiting_resolution_verification`, resolve `200`, speed feedback `warning` / `SLOW DOWN` (`3` aggregates: `1` within / `1` above / `1` uncertain), privacy flags all `false`. |
| Live API & auth smoke check | `/health` → `{"status":"ok"}`, `/ready` → `{"status":"ready","storage":"memory"}`, `/openapi.json` title → `"Road Sentinel Backend"`, unauthenticated `/api/v1/dashboard/summary` → `403`, authenticated with `Origin: http://127.0.0.1:5173` → `200`, `OPTIONS` CORS preflight → `200`. |
| Dashboard tests & build | Vitest: `3` test files, `9` tests passed. `tsc -b && vite build` passed (`dist/assets/index-DC_UDWV-.js`). Production bundle scan found `0` occurrences of `local-synthetic-admin`. |
| Android unit tests & APK | `gradlew.bat :app:testDebugUnitTest :app:assembleDebug --no-daemon` passed; debug APK `14,930,431` bytes ready at `mobile_app/app/build/outputs/apk/debug/app-debug.apk`. |

Not verified in this run: physical Android device install for the latest card-layout APK (phone not attached during last `adb devices` check), PostgreSQL/PostGIS persistence, live CCTV/radar hardware, automated Chrome rendering (no `DevToolsActivePort`), or field accuracy.

### Road Sentinel end-to-end check — 16 December 2026

Run these commands in PowerShell from the directory containing this README after local setup and dashboard dependency installation. Use the synthetic in-memory configuration. The demo runs its own FastAPI test instance and does not populate the running dashboard.

```powershell
.\Start-Road-Sentinel.bat --no-browser
Invoke-RestMethod http://127.0.0.1:8000/ready
& '.\.venv\Scripts\python.exe' -m scripts.run_phase9_demo
& '.\.venv\Scripts\python.exe' -m pytest tests/test_end_to_end.py tests/test_dashboard.py tests/test_signboard.py tests/test_app.py tests/test_phase2.py tests/test_phase5.py tests/test_config.py -q --tb=short
Push-Location dashboard
npm.cmd test
npm.cmd run build
Pop-Location
```

| Check | Observed result |
| --- | --- |
| Launcher and access | Reused running services. Readiness returned `ready` with memory storage. Dashboard summary without credentials returned HTTP 403. |
| Synthetic obstruction | Ingestion returned 201. Verification returned 200 and one advisory became eligible. Maintenance reached `awaiting_resolution_verification`. Authorized resolution returned 200 and the advisory count fell to zero. |
| Speed feedback | Three synthetic measurements produced one within limit, one above and one uncertain. |
| Automated checks | 43 Python tests passed across two runs. All 4 Vitest tests passed. The TypeScript and Vite production build succeeded. All 335 detail files referenced by the built map index parsed as JSON. |
| Edge browser | The running dashboard returned HTTP 200 for authorized summary, queue, tasks and speed analytics requests. Overview displayed four metrics. All four district shortcuts opened their corresponding details without an error banner. Analytics showed eight status counts and four speed totals without page overflow at 390 and 1366 px. Sign-out returned to login. |

To repeat the browser check, open [the local console](http://127.0.0.1:5173/) with the configured admin token and traffic authority operator role. Check Overview, then Map monitoring. Select Chennai, Chengalpattu, Thiruvallur and Kanchipuram in turn. Check that each district lists 12 hazards. Select a pin or dropdown entry and compare the popup and side panel. Close each details panel. Check Analytics at both widths and sign out. Double-click `Start-Road-Sentinel.bat` to launch with the browser automatically.

Starlette reported a TestClient deprecation warning. Rollup removed unsupported purity annotations in Zod. Neither warning prevented completion. The check did not cover cold startup, PostgreSQL/PostGIS, physical GPS, Android, live cameras, radar or model accuracy. The synthetic runner supplies detection events directly. No public warning was sent.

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
