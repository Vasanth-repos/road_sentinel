# Implementation status matrix

| Module | Status | Evidence / limitation |
|---|---|---|
| Environment and ARM64 setup | Implemented and verified | Windows ARM64, JDK 17, Python ARM64, ONNX CPU, OpenCV ARM64, Node 25; Docker ARM64 engine available |
| FastAPI backend and Safety Assurance | Implemented and verified | 46 Python tests; loopback health and API smoke checks |
| PostgreSQL/PostGIS | Verified in isolated integration | Migration, revision, authenticated hazard CRUD/lifecycle and container-restart persistence pass through explicit x86 emulation; main-database adoption and native ARM64 performance remain open |
| Geospatial association | Implemented and verified in unit tests | Real road dataset/persistence not validated |
| YOLOX/AI pipeline | Implemented but unverified end-to-end | CPU synthetic inference and deterministic reasoning; no approved annotated footage |
| Camera calibration/reasoning | Implemented and verified synthetically | Field calibration and homography validation deferred |
| Android app | Implemented but unverified on device | Debug APK built; 4 unit tests; no emulator/device connected |
| Authority dashboard | Implemented and verified locally | Strict TS build, 4 Vitest tests, loopback smoke; browser automation/PostGIS data pending |
| Closed-loop lifecycle/tasks | Partially verified | Persistent hazard verification/resolution and advisory withdrawal pass in isolation; durable dashboard task/audit persistence pending |
| Speed feedback simulator | Implemented and verified synthetically | 6 Python tests, 4 frontend tests; no radar/hardware/regulatory validation |
| Privacy/security | Partially implemented | Backend RBAC and privacy tests exist; production sessions/HTTPS/CSRF/CORS review pending |
| Public deployment | Deferred by design | No live CCTV, government integration, public warnings or roadside deployment |
