# Requirements traceability

| Requirement | Module | Test / validation | Status |
|---|---|---|---|
| Privacy-first road metadata | `ai_engine/privacy.py` | `test_phase5.py` export contract | Passed synthetically |
| Conservative hazard reasoning | `ai_engine/reasoning.py` | Phase 5 synthetic scenarios | Passed synthetically |
| Backend assurance authority | `viashield/assurance.py` | `test_end_to_end.py` | Passed |
| Authorized verification | `viashield/security.py`, `viashield/service.py` | `test_end_to_end.py`, dashboard tests | Passed |
| Closed-loop withdrawal | `viashield/service.py` | `test_end_to_end.py`, demo runner | Passed synthetically |
| Anonymous speed feedback | `signboard/` | `test_signboard.py` | Passed synthetically |
| Aggregate-only speed analytics | dashboard API | `test_dashboard.py`, demo runner | Passed synthetically |
| Android local relevance | `mobile_app/` | 4 Android unit tests | Passed unit-only; device blocked |
| Dashboard access control | `viashield/api.py` | `test_dashboard.py` | Passed |
| PostGIS persistence | migrations/database | Docker integration | Blocked: daemon unavailable |
| Real-world accuracy/field safety | approved data/device | none available | Deferred |
