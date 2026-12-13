# Database Schema

The initial migration defines `road_segments`, `authorized_sources`, `hazard_observations`, `hazards`, `safety_decisions`, `road_coverage`, `static_advisories`, `hazard_lifecycle_history`, `authority_users` and `regional_advisories`.

All geographic columns use SRID 4326. Point, line, polygon and generic advisory geometries have GiST indexes. Foreign keys connect observations and hazards to authorized sources and verified road segments. Hazard decisions and lifecycle history are separate records so publication and resolution remain auditable.

The migration derives initial DDL from checked-in SQLAlchemy metadata and creates the PostGIS extension. The downgrade enumerates only the Phase 3 tables in reverse dependency order; it does not call a global metadata drop. Before production use, add explicit enum check constraints for every lifecycle and verification value.
