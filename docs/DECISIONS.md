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
