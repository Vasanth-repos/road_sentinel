# Features

## Milestone 1

- Synthetic stationary vehicle obstruction events.
- Authenticated source ingestion.
- Strict Pydantic schema with no personal, GPS-history, face, plate, device, or vehicle-identity fields.
- In-memory event repository.
- Safety lifecycle states: `pending_review`, `published`, `expired`, and `resolved` as distinct concepts.
- Regional advisories expose only verified, known-coverage, unexpired events.
- Deterministic fake-clock tests.

## Deferred

PostGIS, Android local matching, TTS, dashboards, fixed-camera perception, potholes, diversions, wrong-way detection, radar, signs, and public alerts require later validation and approval.
