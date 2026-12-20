# Credential rotation guide

For local synthetic mode, stop loopback services, replace `ROAD_SENTINEL_SOURCE_TOKEN` and `ROAD_SENTINEL_ADMIN_TOKEN` in the process environment, and restart. Never place real values in `.env.example` or Git.

Production rotation is not implemented and requires approved persistent identity/session schema and key management.
