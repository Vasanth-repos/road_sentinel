# Security audit

Positive controls: strict Pydantic input models, extra-field rejection in core schemas, source/admin headers, role checks, request-size limit, safe structured logging intent, no raw footage endpoint, and backend authorization for dashboard operations.

Findings: development defaults exist in viashield/config.py and .env.example; production startup must fail closed when secrets are unchanged. Authentication is static-token based and has no rotation, rate limiting, replay protection or persistent audit store. npm audit could not run because the dashboard lockfile is absent in the current working tree. Docker/PostGIS and deployment hardening are unverified. Severity: high before any network exposure.

