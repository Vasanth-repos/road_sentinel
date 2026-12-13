# API

Implemented local endpoints:

- `GET /health` returns service health.
- `POST /events` accepts the synthetic obstruction schema and requires `X-Source-Token`.
- `GET /advisories` returns only currently publishable events.

The event fields are `event_id`, `source_id`, `segment_id`, `direction`, `observed_at`, `expires_at`, `evidence_status`, `coverage_status`, and `hazard_type`. Unknown fields are rejected. Proposed versioned regional and case endpoints remain deferred.
