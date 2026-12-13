# Production architecture proposal

Authorized edge devices perform local inference and retain raw footage locally. Only minimal road-level metadata crosses a mutually authenticated channel to FastAPI, PostgreSQL/PostGIS and regional advisory services. Android performs local relevance checks; the authority dashboard performs authenticated review. Monitoring, backups, configuration provenance and rollback are separate operational concerns.

This is a design, not a deployment. PostGIS, TLS, managed secrets, regional authorization, HA, backup/restore and device management are not verified.
