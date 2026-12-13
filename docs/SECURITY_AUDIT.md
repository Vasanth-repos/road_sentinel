# Security audit

Verified locally: backend token/role checks, endpoint-specific dashboard roles, strict Pydantic extra-field rejection, request-size middleware, source token checks, allowlisted signboard messages and no frontend credential embedding.

Open findings: prototype header-token authentication is not a production session system; HTTPS/CSRF/CORS/rate-limiting/region authorization and durable audit integrity require production work; npm audit reports 8 vulnerabilities (3 moderate, 2 high, 3 critical). No external systems were scanned.
