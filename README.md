# Road Sentinel

**Prevent Before Impact · Privacy First · Reliability First · Prevention First**

Road Sentinel is designed to **warn drivers through the mobile app when a verified hazard lies ahead on their route** and **show authorities where the hazard is and what action it needs** through a dashboard. The aim is to help prevent crashes that happen when drivers see a hazard too late to react.

This prototype is designed to work in four districts of Tamil Nadu: Chennai, Tiruvallur, Kancheepuram, and Chengalpattu.

## 1. Theme and problem

**Theme — Safer Speeds on Rural Roads and Highways.** In India in 2024, rural areas accounted for **70.8% of road deaths**, and over-speeding was linked to **about 70% of crashes**. National Highways accounted for **36.6% of deaths** and **about 31% of reported accidents**. These national figures come from MoRTH’s *Road Accidents in India 2024*, as cited in the project pitch deck.

The theme covers speed management, road design, low-cost enforcement, signage and night visibility. Road Sentinel focuses on two parts of that challenge: warning drivers about a verified obstruction ahead and demonstrating anonymous speed feedback on a simulated roadside sign.

**Problem.** Unsafe speeds, unexpected road hazards and poor visibility reduce the time available for drivers to react safely. Rural roads and highways need timely and reliable warnings about dangerous road conditions.

*Current prototype focus:* stationary active-lane vehicle obstructions, camera coverage visibility, closed-loop resolution, and simulated rural-approach speed feedback. Other hazard classes remain future phases requiring approved datasets and validation.

## 2. Solution overview

Road Sentinel is a privacy-first road safety application that provides reliable, location-relevant warnings before road users encounter dangerous situations. It combines authorized road infrastructure, verified road information and intelligent safety checks to support accident prevention without collecting personal travel histories.

Consider a truck stopped in a travel lane just beyond a bend. A driver who first sees the truck on rounding the bend may have little time to slow down. An advance warning can give the driver time to ease off the accelerator, check surrounding traffic, and prepare to stop before reaching the obstruction.

- **For drivers**, the prototype’s driving-mode demo shows how the app can announce a verified obstruction on the road ahead. The app matches the warning to the route on the device, without uploading the driver’s location history.
- **For authorities**, the dashboard shows the suspected obstruction on a map. Traffic operators review the evidence and verify or reject the report. For a verified hazard, maintenance teams can track clearance work, and an authorized operator confirms resolution before closing the incident.
- **Rules:** missing coverage never means a road is clear; an expired alert never means a hazard is resolved.

| Existing approach | Road Sentinel |
| --- | --- |
| Post-crash monitoring & enforcement | Prevention-first interventions |
| Identifies vehicles / people | Anonymous road-level intelligence |
| Publishes raw AI alerts | Verifies via Safety Assurance Engine first |
| Shows monitored feeds only | Surfaces blind spots (`unknown ≠ safe`) |
| Uploads user location | On-device location matching (no GPS history) |
| Isolated incident logging | Closed-loop verified hazard resolution |
| Standalone systems | Connected detection, assurance & warning layer |

## 3. How it works

1. **Authorized inputs** — existing CCTV (recorded sample footage in prototype), road maps, and aggregate accident records.
2. **Hazard detection** — `YOLOX` ONNX + `ByteTrack`, calibrated lane zones, stationary duration, and traffic context (`ai_engine/`).
3. **Privacy protection** — exports anonymous road-level metadata only (no faces, plates, images, or track IDs).
4. **Secure road database** — stores segments, coverage, decisions, and lifecycle history (in-memory demo default; PostgreSQL/PostGIS schema in `migrations/`).
5. **Preventive warnings** — virtual digital signboard simulator (`signboard/`), Android Driving Mode voice preview, and authority dashboard (*no live public alerts*).
6. **Closed-loop resolution** — `Investigate → Resolve → Verify → Update`; authorized review is required to withdraw an unresolved hazard.

**Safety Assurance gate:** `Hazard detected → Enough evidence? → Yes: Warn / No: Recheck` (confidence score alone cannot publish an alert).

- **Stack:** Python, OpenCV, FastAPI, PostgreSQL/PostGIS, ONNX Runtime, HTTPS + RBAC, React/TypeScript/Leaflet, OpenStreetMap, Kotlin/Compose/Room/TTS.
- **Rollout:** (1) approved recorded-data prototype → (2) shadow testing without public alerts → (3) controlled authorized pilot → (4) scale after safety/privacy validation.
- **Pilot blockers:** camera permission, verified road data, and production integration.
- **Target evaluation metrics:** overspeeding & validated near-miss conflicts per 1,000 vehicles, precision/recall/false alerts, end-to-end latency & distraction, and exposure-adjusted crash rates vs a comparison corridor.

## 4. Setup and run

Legacy `VIASHIELD_*` environment variables remain accepted as fallbacks for `ROAD_SENTINEL_*`.

From the repository root in Windows PowerShell (requires Python 3.13 and Node.js; no Docker or camera hardware needed for the local demo):

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
npm.cmd ci --prefix dashboard
.\Start-Road-Sentinel.bat
```

- **Console:** http://127.0.0.1:5173/ (`Overview`, `Map monitoring`, and `Driving mode` open without login).
- **Operator login *(local synthetic loopback demo only)*:** role `traffic_authority_operator`, token **`local-synthetic-admin`** (from [config/demo.env.example](config/demo.env.example) / [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md); replace before any non-synthetic use).
- **API & docs:** http://127.0.0.1:8000/ready · http://127.0.0.1:8000/docs
- **Map:** opens zoomed to **Chennai, Thiruvallur, Kanchipuram, and Chengalpattu** on online OpenStreetMap tiles (all India at zoom `4–19`), with **All India** in the toolbar and offline fallback via the layer control (`india-states.geojson` + `dashboard/public/districts/`).
- **Android APK:** easy-access copy at **`C:\road_sentinel\RoadSentinel.apk`** (`15,888,237` bytes, SHA-256 `9F8214EB35EE62713CDD5CB514656C39FC076B8AB021BDC6D1A1D63066C66998`), or build from `mobile_app/`:

```powershell
Push-Location mobile_app; .\gradlew.bat :app:assembleDebug; adb install -r app\build\outputs\apk\debug\app-debug.apk; adb reverse tcp:8000 tcp:8000; Pop-Location
```

- **Driving Mode (Android & Web):** opens immediately on the map with foreground-only on-device GPS, start/end trip picker (Android) or 3 Chennai corridors (Web), **500 m** voice alert window (`TextToSpeech` / `speechSynthesis`), and hazard details dialog.
- **Video demo (optional):** requires local `models/yolox_s.onnx` listed in [models/MODEL_MANIFEST.md](models/MODEL_MANIFEST.md) and an authorized 12–60 s fixed-camera clip.
- **Quick checks:** `.\.venv\Scripts\python.exe -m pytest tests -q` · `.\.venv\Scripts\python.exe -m scripts.run_phase9_demo` · `npm.cmd test --prefix dashboard` · `npm.cmd run build --prefix dashboard`.

## 5. Data or components

| Input / Dataset | Purpose and limits |
| --- | --- |
| Synthetic detection & speed fixtures | Repeatable stopped-truck and corridor speed demos; no real CCTV or personal records. |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL) & DataMeet | Online all-India tiles + offline `dashboard/public/india-states.geojson` (36 states/UTs, pre-2019 names) and 335 verified 4-district cells in `dashboard/public/districts/`. See [data/chennai/README.md](data/chennai/README.md). |
| Historical crash records | [accident-history.json](dashboard/src/history/accident-history.json) (MoRTH 2014 `TN-101`/`TN-102` + TN Jan–Jun 2025 provisional district totals); kept strictly separate from live alerts. |
| Candidate datasets *(not bundled in Git)* | `BMD-45` (vehicles), `India Driving Dataset (IDD)`, `RDD2022` (road damage), `ROADWork` (construction), `MoRTH` / `Open-Meteo` (crash/weather); require license & privacy review before use. |

## 6. Results

The **25 December 2026** verification used synthetic inputs on a Windows ARM64 development machine. [End-to-end test report](docs/END_TO_END_TEST_REPORT.md)

| Check | Observed result |
| --- | --- |
| Backend | 96 tests passed with one Starlette/HTTPX deprecation warning. |
| Hazard lifecycle and persistence | In a freshly migrated PostGIS database, ingestion returned 201 and operator verification returned 200. One advisory appeared. After authorized resolution, zero advisories remained. A new application process read the resolved hazard. |
| Dashboard | 10 tests passed and the production build succeeded. In Edge, selecting a pin opened hazard details. A simulated drive started and paused. Five repeated switches between the overview and driving mode completed without a map redraw error. |
| Android | 12 unit tests passed and the debug APK built successfully. |

**Limits.** The synthetic workflow tests software behavior. Real-road detection accuracy, night-time performance, physical-phone GPS and notification delivery, and accident reduction remain unverified. Dashboard tasks and speed aggregates use in-memory storage. Public deployment remains gated on field validation. [Deployment readiness](docs/DEPLOYMENT_READINESS.md)

## 7. Demo and pitch links

- **GitHub repository** — [Vasanth-repos/road_sentinel](https://github.com/Vasanth-repos/road_sentinel)
- [Idea Submission deck](https://drive.google.com/file/d/1aCUgU0gMT8bgchlEot0T5Ij3SKlwuejS/view)
- [Road Sentinel pitch deck](https://drive.google.com/file/d/19ouSs462hiI4gVuJa3QZFi4fdvCY0Mb4/view?usp=sharing)
- **Demo video (Google Drive)** — [Road Sentinel Demo Video](https://drive.google.com/file/d/1F4dRGuk6Gh-b0pPk2dKVBGfB97NOTvhR/view?usp=drivesdk)

## 8. Team

| Member | Role | Responsibilities |
| --- | --- | --- |
| **Tharunprasath S** | Team Lead & Developer | Project Architecture · Backend Development · System Integration |
| **Vasanthabalan B** | ML Engineer & Analyst | Machine Learning Model · Data Analysis · Performance Testing |
| **Sudharsan S** | Frontend Developer | Web & Mobile App · UI/UX Design · User Experience |
| **Sudhashini S** | DevOps & Researcher | Deployment & Hosting · Documentation · Research & Insights |

---

*Detailed engineering docs live in `docs/` (`PROGRESS.md`, `DECISIONS.md`, `BACKEND_ARCHITECTURE.md`, `DATABASE_ARCHITECTURE.md`, `RURAL_SPEED_STRATEGY.md`, `DEPLOYMENT_READINESS.md`), `audit/`, and `research/`. Rules in `AGENTS.md` override older reference documents.*
