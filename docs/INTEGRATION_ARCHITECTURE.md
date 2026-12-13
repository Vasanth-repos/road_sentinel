# Integration architecture

The Phase 9 loopback demo composes the existing AI pipeline, backend observation endpoint, authorized verification, task store, resolution workflow, advisory withdrawal and aggregate-only signboard endpoint. It uses `TestClient` and deterministic synthetic inputs; this is a controlled integration test, not a live deployment.

The Android and dashboard applications retain independent contracts. Android sync uses regional metadata and the dashboard uses role-protected endpoints. Individual signboard measurements remain local; only outcome counts are accepted by the aggregate endpoint.
