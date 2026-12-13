# Emergency stop and rollback

Protected endpoints are `POST /api/v1/operations/emergency-stop`, `POST /api/v1/operations/resume` and `POST /api/v1/operations/rollback`. Global, region and source scopes are supported in the software control plane; global stop suppresses the public advisory feed. Region filtering currently uses a documented segment-prefix convention because region identity is not yet persisted in the in-memory hazard schema. Only authorized roles can operate them; resume and rollback require `system_administrator`.

The controls are tested synthetically. They do not reach disconnected devices instantly. Physical signboard watchdog, credential revocation, configuration distribution and recovery drills remain blocked until hardware and authorized infrastructure exist.
