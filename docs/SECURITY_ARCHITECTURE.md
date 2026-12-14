# Security architecture

The prototype has separate source-token and admin-token dependencies, backend-enforced role checks, strict schemas, request-size limits, Safety Assurance gates and local-only default operation. CORS is explicit and non-credentialed; response hardening headers are applied by the API.

Persistent human identity, machine credential lifecycle, region authorization, signed requests, revocation, replay ledgers and production TLS are future controlled-deployment components.
