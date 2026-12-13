# Security

Authenticated ingestion is mandatory before any network deployment. The local default token is for synthetic development only; deployment must use secret configuration and TLS. Keep secrets out of Git.

Required future controls include source authorization, replay protection, restricted logs, role-based authority access, encryption in transit and at rest, audit history, dependency review, packet/log/cache privacy checks, and fail-closed dynamic alerts. No enforcement, identity display, or public alerting is implemented.

## Phase 2 controls

- Strict Pydantic input with `extra="forbid"` rejects personal-data fields and unknown fields.
- Source ingestion uses `X-Source-Token`; verification and resolution require `X-Admin-Token` plus an allowed role.
- Request bodies with a declared content length above 64 KiB are rejected.
- Logs use route/service metadata only; credentials and payloads are not logged.
- The API is intended for loopback-only synthetic development. TLS, secret rotation, rate limiting, audit persistence and deployment hardening remain unresolved before network use.
