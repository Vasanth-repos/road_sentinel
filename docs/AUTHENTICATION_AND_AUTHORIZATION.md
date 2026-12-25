# Authentication and authorization

Local synthetic mode uses environment-provided source/admin tokens and explicit role headers for prototype testing. Token comparison is constant-time. Non-synthetic mode rejects placeholder credentials.

Only the built-in loopback demo authority token supports switching among demo roles. For a custom authority token, the requested role must match the server-configured `ROAD_SENTINEL_ADMIN_ROLE`. Individual operator identity and multi-user credential management remain deployment requirements.

This is not a production identity system: password login, refresh sessions, rotation, revocation, region assignment and machine-signed requests are not implemented.
