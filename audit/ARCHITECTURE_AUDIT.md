# Architecture audit

The modular monolith boundary is appropriate for the prototype: API, assurance, lifecycle, repository, database, AI adapters, dashboard and mobile client are separated. Public advisories are filtered through assurance and lifecycle state. PostGIS integration is designed but not operationally proven. The legacy /events and /advisories routes remain compatibility shims and increase the API surface; they require explicit deprecation planning before production.

Primary architectural risks are default configuration secrets, in-memory state, lack of persistent audit verification, no current database smoke test, and an unverified YOLOX output contract. Keep the detector interface model-neutral and require a golden-output test before model selection.

