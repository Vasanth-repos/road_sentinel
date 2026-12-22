# Road Sentinel — Full Project Description

**Prevent Before Impact · Privacy First · Reliability First · Prevention First**

Road Sentinel is a software-first, privacy-first, reliability-driven **preventive road safety and hazard management prototype**. Rather than only reacting after a crash occurs, it transforms existing authorized roadside CCTV infrastructure into a proactive hazard-detection, safety-validation, advance-warning, and closed-loop resolution system.

---

## 1. Problem Statement

Road accidents are driven not only by driver error, but also by unresolved road-environment hazards and fragmented monitoring systems:

- **Scale of the problem:** As cited in [README.md](README.md) (MoRTH *Road Accidents in India 2024*), India recorded **487,707 crashes** and **177,175 fatalities**, with **70.8%** of deaths occurring in rural areas, **~70%** of crashes linked to over-speeding, and **36.6%** of deaths on National Highways. Two-wheeler riders (`45.1%` of NH deaths) and pedestrians (`17.6%`) are disproportionately affected.
- **High-risk road hazards:** Stationary vehicles in active lanes, unplanned roadside truck parking, blind curves, work-zone lane tapers, poor night visibility/glare, waterlogging, village/school crossings, and camera blind spots.
- **System gaps:**
  - Conventional CCTV systems are passive and operator-dependent.
  - Raw AI detections can produce false positives that erode trust or cause unsafe sudden braking.
  - Camera offline/blind-spot states are often treated implicitly as "no hazard" instead of **unknown coverage**.
  - Hazard detection, driver warning, maintenance dispatch, and verified resolution are disconnected.

---

## 2. Proposed Solution

Road Sentinel introduces an integrated **Prevention-First, Privacy-First, Reliability-First** pipeline:

1. **Context-Aware Vehicle Detection & Tracking (`ai_engine/`):**
   - Runs `YOLOX-S` (ONNX) + `ByteTrack` on roadside video frames with calibrated active-lane polygons, road-contact-point projection, and bounding-box-aware motion/stationary estimation ([`ai_engine/detectors/yolox_onnx.py`](ai_engine/detectors/yolox_onnx.py), [`ai_engine/trackers/bytetrack.py`](ai_engine/trackers/bytetrack.py), [`ai_engine/motion.py`](ai_engine/motion.py), [`ai_engine/pipeline.py`](ai_engine/pipeline.py)).
   - Distinguishes passing traffic from persistent stationary obstructions inside active lanes.
2. **Privacy-First Edge Metadata:**
   - Exports only anonymous road-level metadata (segment, direction, hazard type, duration, confidence) — no faces, license plates, personal identities, or continuous GPS tracking.
3. **Safety Assurance Engine ([`road_sentinel/assurance.py`](road_sentinel/assurance.py)):**
   - Validates every candidate against detection confidence, camera health/frame quality ([`ai_engine/video.py`](ai_engine/video.py)), freshness, and operator verification before any public warning is eligible.
   - Enforces **Reliability First**: missing camera coverage is reported as `unknown_coverage` (never "safe"), and alert expiry never marks a hazard resolved.
4. **Camera Coverage Intelligence ([`road_sentinel/coverage.py`](road_sentinel/coverage.py)):**
   - Separately tracks `monitored`, `limited_coverage`, and `unknown_coverage` road segments and camera health (`healthy`, `degraded`, `unavailable`).
5. **Proactive Warnings & Authority Operations:**
   - **Web Authority Console (`dashboard/`):** Interactive Tamil Nadu hazard map, Verification Queue, Hazard Detection Demo (live YOLOX-S + ByteTrack video analysis), Maintenance dispatch, Coverage, Safety Analytics, Audit Logs, and Digital Signboard simulator ([`dashboard/src/App.tsx`](dashboard/src/App.tsx), [`dashboard/src/MapPanel.tsx`](dashboard/src/MapPanel.tsx), [`dashboard/src/VideoDemo.tsx`](dashboard/src/VideoDemo.tsx), [`dashboard/src/SignboardSimulator.tsx`](dashboard/src/SignboardSimulator.tsx)).
   - **Driving Mode (`DrivingMode.tsx` & Android `mobile_app/`):** Foreground-only on-device route preview with **500 m** advance **Web Speech / Android TTS** voice alerts.
6. **Closed-Loop Hazard Lifecycle ([`road_sentinel/lifecycle.py`](road_sentinel/lifecycle.py)):**
   - Tracks hazards through `detected → pending_verification → verified → active → under_investigation → resolved` (plus `expired` / `rejected`), separating maintenance task completion from verified hazard closure.

---

## 3. Technologies Used

| Layer | Technologies |
| --- | --- |
| **AI & Computer Vision** | Python 3.13, `YOLOX-S` (`ONNX Runtime`), `ByteTrack` (Kalman filter + Hungarian assignment), `OpenCV`, `NumPy`, `Shapely` |
| **Backend API & Domain Logic** | `FastAPI`, `Pydantic`, `Uvicorn`, `SQLAlchemy`, `GeoAlchemy2`, `Alembic`, PostgreSQL / PostGIS (schema in `migrations/`, in-memory repository for local demo) |
| **Web Authority Dashboard** | `React`, `TypeScript`, `Vite`, `TanStack Query`, `Zod`, `Leaflet`, `Vitest`, Web Speech API (`speechSynthesis`) |
| **Mobile Companion App** | `Kotlin`, `Jetpack Compose`, `Room`, Android `TextToSpeech`, Gradle (`mobile_app/`) |
| **Testing & Tooling** | `pytest`, `httpx` (`TestClient`), `vitest`, `tsc`, `ffmpeg` |

---

## 4. Datasets Used

| Dataset / Source | Role in Road Sentinel |
| --- | --- |
| **COCO (`yolox_s.onnx`)** | Pretrained 80-class weights ([`models/registry.json`](models/registry.json)); filtered to `car`, `truck`, `bus`, `motorcycle`, `bicycle`, `person`. |
| **OpenStreetMap (ODbL) & DataMeet** | Online all-India map tiles + offline `dashboard/public/india-states.geojson` and 4-district offline vector tiles (`dashboard/public/districts/`) covering Chennai, Thiruvallur, Kancheepuram, and Chengalpattu. |
| **Published Crash Statistics** | [`dashboard/src/history/accident-history.json`](dashboard/src/history/accident-history.json) — TNSTA Jan–Jun 2025 provisional 4-district totals (`5,813` crashes, `1,083` fatalities) and MoRTH 2014 reference sites, kept strictly separate from live alerts. |
| **KITTI Tracking Fixtures (`data/kitti-tracking/`)** | Tracker comparison benchmarks (`benchmarks/kitti_car_tracker_comparison.json`). |
| **Demo Video & Synthetic Fixtures** | `pexels_hazard_car_night.mp4` (`dashboard/public/demo/`) for the Hazard Detection Demo, plus `12` simulated Tamil Nadu hazards ([`dashboard/src/tamilNaduHazards.ts`](dashboard/src/tamilNaduHazards.ts)) and synthetic backend seed state ([`road_sentinel/synthetic.py`](road_sentinel/synthetic.py)). |

---

## 5. System Architecture

```mermaid
flowchart LR
    A["CCTV / Demo Video"] --> B["AI Engine (YOLOX-S + ByteTrack + MotionEstimator)"]
    B -->|"Anonymous Road Metadata"| C["FastAPI Backend & HazardService"]
    C --> D["Safety Assurance Engine & Lifecycle"]
    D -->|"In-Memory / PostGIS"| E["Repository & Audit Store"]
    D -->|"Verified Advisories"| F["Digital Signboard & Driving Mode (500 m Voice)"]
    E --> G["React Authority Console (Map, Queue, Maintenance, Analytics)"]
```

- **AI Engine (`ai_engine/`):** Decodes frames, checks frame quality (`blur`, `brightness`, `contrast`, `frozen`), runs `YoloXOnnxDetector`, tracks IDs with `ByteTracker`, projects `road_contact_point` into calibrated lane polygons, and emits `RoadLevelObservation` events only after sustained stationary duration (`temporal.py` + `dedup.py`).
- **Backend (`road_sentinel/`):** Exposes REST endpoints in [`road_sentinel/api.py`](road_sentinel/api.py) for hazard ingestion, verification, resolution, coverage, maintenance tasks, speed analytics, audit logs, corridor simulation (`/api/v1/dashboard/corridor-demo`), and local video analysis (`/api/v1/video-demo`).
- **Frontend & Mobile (`dashboard/`, `mobile_app/`):** Consumes backend APIs for authority workflows while rendering local Leaflet/OSM maps, synthetic Tamil Nadu hazard previews, and on-device Driving Mode voice warnings.
