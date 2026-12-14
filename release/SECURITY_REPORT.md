# Security report

Local backend authentication, role checks, strict schemas, request limits and privacy-preserving logs are covered by existing tests. Dashboard production dependency audit could not be reverified in this run because the npm registry audit endpoint was unavailable; the last recorded audit was zero production vulnerabilities after dependency updates.

Open release risks: static-token operation, rotation/replay controls, production HTTPS/session policy, CORS/CSRF deployment review and PostGIS-backed authorization/persistence testing. No external infrastructure was scanned.
