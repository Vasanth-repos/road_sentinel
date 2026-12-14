# Security threat model

Scope: local prototype API, synthetic edge source, dashboard, Android boundary and PostGIS.

| Asset / boundary | Threat | Existing control | Gap / priority |
|---|---|---|---|
| Hazard ingestion | Fake or replayed source request | Token check, source allowlist, event duplicate check | Persistent machine credentials, signed requests and replay state are open (P1) |
| Verification/resolution | Unauthorized lifecycle change | Backend role dependency and lifecycle rules | Region-scoped human identity is open (P1) |
| Database | Injection or inconsistent writes | SQLAlchemy parameterization, constraints, committed migration | Runtime least-privilege users and persistent auth state open (P1) |
| Dashboard | Credential leakage / XSS | Password input, no raw HTML rendering, backend auth | Production session design open (P1/P2) |
| Browser API | Cross-origin misuse | Explicit local CORS and no credentialed CORS | Deployment-origin review open (P2) |
| Transport | Interception | Loopback-only development default | Trusted TLS/reverse proxy not implemented (P1) |
| Privacy | GPS, identity or raw video exposure | Strict schemas and local metadata export | Device/deployed runtime verification open (P1) |

No external infrastructure was scanned. Attack probabilities are not assigned.
