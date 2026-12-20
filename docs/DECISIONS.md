# Decisions

## 2026-12-12 — Milestone 1 boundary

Use synthetic stationary obstruction events, FastAPI/Pydantic, an in-memory repository, authenticated ingestion, a fake clock, and focused pytest coverage. Defer databases, mobile clients, perception models, live feeds, and public warnings.

## 2026-12-12 — Requirements precedence

`AGENTS.md` and current project context override historical reports and proposals. Privacy, reliability, and prevention remain mandatory; no rejected identity, tracking, enforcement, or unverified-warning feature is reintroduced.

## 2026-12-12 — Model/runtime selection

Use pretrained models as benchmark candidates, not as approved production components. Start with YOLOX Nano/Tiny/Small exported to ONNX Runtime CPU on Windows ARM64. Treat RF-DETR Nano as optional. Evaluate Qualcomm QNN separately only after CPU reproducibility and actual-device compatibility are established.

## 2026-12-12 — Licensing and data gate

Do not download or redistribute weights until the exact checkpoint, hash, implementation license, weight terms, dataset terms, and third-party notices are recorded. YOLOX code is Apache-2.0 but its official checkpoint links did not expose a separate weight license in the verified page; ByteTrack code is MIT but references YOLOX weights. RF-DETR Nano and the Qualcomm Yolo-X model card state Apache-2.0, subject to artifact-level verification.

## 2026-12-12 — Download boundary

Download only official benchmark artifacts needed for the future CPU baseline: YOLOX Nano/Tiny/Small, official YOLOX-S ONNX, and RF-DETR Nano. Keep them outside version control. Do not redistribute YOLOX weights until their separate weight terms are confirmed. Defer datasets, raw footage, RDD community weights, and QNN assets until permissions, storage, and actual-device compatibility are approved.

## 2026-12-12 — Phase 2 backend boundary

Keep the backend as one modular FastAPI process with an in-memory repository. Strict road-level synthetic schemas, explicit assurance decisions, lifecycle transitions, coverage states and role authorization are implemented before persistence or perception. The old Milestone 1 routes remain as compatibility shims; new integrations use `/api/v1/`.

## 2026-12-12 — Prototype assurance policy

Unverified, low-confidence, unhealthy-source, invalid-geometry, unknown-coverage, stale and duplicate observations may be stored for restricted review but cannot become advisories. Thresholds are configuration defaults only and are not safety validation results.

## 2026-12-13 — Phase 3 persistence boundary

Use PostgreSQL/PostGIS through an ARM64 Linux container and SQLAlchemy/Alembic. Use pure-Python Psycopg on Windows ARM64 because the requested binary extra had no compatible wheel. Keep memory storage as a test fallback until actual PostGIS migrations and restart persistence pass.

## 2026-12-13 — Phase 4 CPU baseline

Use ONNX Runtime CPU first. Do not select a model from an unlabeled synthetic latency run. The verified YOLOX-S artifact is a pipeline baseline only; its measured latency is not suitable evidence for real-time deployment and no accuracy claim is made.

## 2026-12-13 — Phase 5 pipeline boundary

Use YOLOX-S through the existing model-neutral detector interface and CPU ONNX Runtime as the initial local prototype. Keep video, calibration, tracking, motion, traffic context, reasoning and privacy export as replaceable modules. Do not introduce a public dashboard, mobile app, live CCTV, identity recognition, speed estimation or automatic warnings.

## 2026-12-13 — Mobile privacy boundary

Implement the Android prototype with foreground-only location permission, short-lived in-memory location values, local relevance decisions and bounded Room advisory metadata. Backend publication eligibility remains authoritative. Do not add background location, GPS uploads, analytics, advertising, account requirements or public driving warnings. Mark APK/device acceptance blocked until Gradle and a test device are available.

## 2026-12-13 — Authority dashboard boundary

Use a React/TypeScript/Vite dashboard with backend-enforced prototype roles and bounded polling. Keep task management separate from hazard lifecycle, use MapLibre only with local/synthetic road geometry initially, and label all in-memory values synthetic. Do not expose raw CCTV, vehicle identities, personal GPS or frontend-only authorization.

## 2026-12-13 — Speed signboard boundary

Implement Phase 8 as a local software simulator only. Use verified direction-specific speed limits, uncertainty intervals, target-attribution safeguards and allowlisted advisory messages. Unknown limits, stale/ambiguous measurements, invalid calibration, unavailable sensors and controller failures fail closed. Physical radar and roadside deployment require separate calibration, human-factors, authority and regulatory approval.

## 2026-12-13 — Phase 9 integration boundary

Use one deterministic loopback demo runner and preserve FastAPI as the authoritative state machine. Add aggregate-only speed ingestion rather than individual speed records. Keep PostGIS, devices, radar, live footage, browser/device automation and public deployment explicitly blocked until their prerequisites are independently verified.

## 2026-12-13 — Phase 5 conservative reasoning

An obstruction candidate requires active-lane occupancy, valid calibration, stable tracking, elapsed stationary duration, healthy source quality and non-congestion evidence. Shoulder/legal parking and uncertain contexts are suppressed. The backend Safety Assurance Engine and authorized verification remain final publication controls.

## 2026-12-13 — Phase 10 deployment safety boundary

Add backend-enforced shadow mode, scoped emergency-stop controls, explicit rollback metadata and ten deployment gates. Gates default to not approved; software test success cannot authorize public-road deployment. Resume and rollback require a system administrator, and all field, hardware, legal and independent-review work remains blocked until explicit approval.

## 2026-12-13 — Phase 11 evidence boundary

Treat stopped-vehicle detection, edge analytics, map matching, tracking and anonymous speed feedback as established prior-art domains. Pursue only measurable system-level hypotheses around assurance-gated publication and privacy-filtered road metadata. Synthetic experiment outputs are labeled as such; no novelty, patentability, freedom-to-operate or world-first claim is permitted without qualified professional review and independent evidence.

## 2026-12-13 — Phase 12 outreach boundary

Prepare official-source stakeholder registers, draft collaboration materials and a local-only status registry. Do not contact organizations, submit applications, sign agreements, share confidential invention details or access infrastructure without explicit user approval and applicable institutional/legal review.

## 2026-12-13 — Phase 13 commercialization boundary

Use software licensing, integration and support as the only permitted revenue hypotheses; never monetize personal mobility, identity, enforcement or safety priority. Keep financial models assumption-driven and separate from safety services. No market size, price, customer demand, revenue, valuation or commercial viability is considered validated without customer/procurement evidence.

## 2026-12-14 — Phase 15 readiness boundary

Stop continuous optimization at the readiness gate while migration persistence, deployment authentication, ground-truth evaluation, model licensing and device/field validation remain open. Synthetic regression evidence may support software maintenance but cannot justify model promotion, safety-threshold changes or production claims.

## 2026-12-14 — Stage 16.2 security boundary

Keep local synthetic header tokens only for loopback demonstrations. Harden token comparison, CORS and response headers now, but do not invent a production identity/session system without approved persistent security-state schema, key provisioning and independent review. Public deployment remains disabled.

## 2026-12-20 — Rural approach simulation

Keep sign decisions in Python. The authenticated local POST `/api/v1/dashboard/corridor-demo` returns an expiring synthetic message and independent before/after distributions. The browser subtracts request latency from the display lifetime. The simulation rejects extra fields and does not write to the advisory feed or analytics store.

Use a single fictional eastbound village approach with user-adjustable test limits. Sample age must be nonnegative and below ten seconds. Invalid limits suppress comparisons. Each available distribution uses 60 generated measurements with a fixed uncertainty of 2 km/h. P85 uses nearest rank. An absent counter yields null speeds. A crossing P85 that fails to decrease prompts review only. No individual vehicle is matched between sites.
