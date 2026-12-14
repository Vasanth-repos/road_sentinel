# Stage 16.3 integration status

| Boundary | Status | Evidence / limitation |
|---|---|---|
| Alembic → PostGIS | Verified in isolation | Clean migration, `0001_initial`, 14 public tables |
| API → PostGIS repository | Verified in isolation | Authenticated ingest, source-to-road authorization, get, duplicate rejection, update and restart persistence |
| Safety Assurance → persisted decision | Partially verified | Decision persisted and updated; policy remains prototype-only |
| Hazard lifecycle → history | Verified in isolation | All four verification/activation/investigation/resolution transitions persisted and returned after restart |
| AI → API publisher | Blocked | No approved real footage/licensing-ready end-to-end artifact |
| API → dashboard | Partially verified | API contracts/tests exist; full PostGIS-backed browser workflow pending |
| Maintenance tasks | Simulation only | Dashboard store remains in-memory |
| Regional advisory database feed | Partially implemented | Repository read routes exist; automatic generation/versioning not complete |
| Android sync/runtime | Contract/build only | No device/emulator runtime validation |
