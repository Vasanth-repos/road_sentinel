# Database

Milestone 1 uses an in-memory repository keyed by `event_id`; no persistence or migration is approved yet.

The later proposed model separates road segments, source/coverage health, observations, hazards and versions, an outbox, restricted authority cases/audit, and aggregate metrics. It must not store personal travel histories, precise user routes, faces, plates, or persistent vehicle identifiers. PostgreSQL/PostGIS is deferred until Milestone 1 acceptance and review.
