# AI/backend integration

`RoadLevelObservation` is the privacy boundary. A candidate can be serialized locally and adapted to the existing `/api/v1/observations` endpoint only after source authentication and schema mapping. Backend assurance remains the final gate; AI output never directly becomes an advisory.

The current phase provides local processing and synthetic output. PostgreSQL/PostGIS integration is reused through the existing backend when its deployment prerequisites are available. Network retries, live CCTV and public deployment remain out of scope.
