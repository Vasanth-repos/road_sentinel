# Threat model

Assets: advisory integrity, source credentials, operator credentials, calibration/configuration, audit records and road-level metadata. Threats: forged source, replay, unauthorized role, stale data, malicious configuration, model replacement, leakage, denial of service and disconnected-device failure.

Current mitigations: token/RBAC checks, strict schemas, bounded requests, fail-closed assurance, synthetic-only data, scoped stop/rollback controls and audit hooks. Missing before deployment: TLS, managed secrets, key rotation, replay protection, region authorization, immutable audit, network segmentation, backup security, incident response and independent penetration review.
