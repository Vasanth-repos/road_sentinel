# Security audit

Positive controls: strict Pydantic input models, extra-field rejection in core schemas, source/admin headers, role checks, request-size limit, safe structured logging intent, no raw footage endpoint, and backend authorization for dashboard operations.

Findings: development defaults exist in road_sentinel/config.py and .env.example; production startup must fail closed when secrets are unchanged. Authentication is static-token based and has no rotation, rate limiting, replay protection or persistent audit store. Dashboard production dependency audit now reports zero vulnerabilities after the reviewed MapLibre/Zod update. Docker/PostGIS persistence and deployment hardening remain unverified. Severity: high before any network exposure.

