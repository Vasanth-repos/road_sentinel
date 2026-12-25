# Security

Authenticated ingestion is mandatory before any network deployment. The local default token is for synthetic development only; deployment must use secret configuration and TLS. Keep secrets out of Git.

Required future controls include source authorization, replay protection, restricted logs, role-based authority access, encryption in transit and at rest, audit history, dependency review, packet/log/cache privacy checks, and fail-closed dynamic alerts. No enforcement, identity display, or public alerting is implemented.

## Phase 2 controls

- Strict Pydantic input with `extra="forbid"` rejects personal-data fields and unknown fields.
- Source ingestion uses `X-Source-Token`; verification and resolution require `X-Admin-Token` plus an allowed role.
- The API checks declared size and counts incoming body bytes before route processing. The default limit is 64 KiB, including streamed uploads.
- Logs use route/service metadata only; credentials and payloads are not logged.
- The API is intended for loopback-only synthetic development. TLS, secret rotation, rate limiting, audit persistence and deployment hardening remain unresolved before network use.

## Local configuration

The bundled synthetic credentials require a local peer. Keep the demo on loopback and separate it from reverse proxies and public tunnels. For a custom authority token, configure its permitted role with `ROAD_SENTINEL_ADMIN_ROLE` (default `traffic_authority_operator`). Authority and source tokens must differ.

Set `POSTGRES_PASSWORD` privately for Compose and supply the matching `ROAD_SENTINEL_DATABASE_URL` to the application and Alembic. Compose binds the database to IPv4 loopback. Existing volumes retain their initialized credentials. Recreate an existing container to apply a new port binding and retain its volume.

## Secure development workflow

1. Review changes to API routes, data flows and privileges against the [threat model](THREAT_MODEL.md). Identify which component authorizes each operation.
2. Inspect staged files for credentials, signing keys, personal data and raw footage. Keep secret values outside version control.
3. Test permitted and denied operations, request limits and privacy boundaries with synthetic fixtures. Record results and outstanding defects.
4. Before deployment, review dependency advisories, backup restoration, transport security and identity management against the [deployment criteria](DEPLOYMENT_READINESS.md).
