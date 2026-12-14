# Replay protection report

Duplicate event IDs are rejected by the service path and database uniqueness is present for persisted observations. This protects legitimate idempotent retries for the same event ID.

Full machine-request replay protection is **not implemented**: there is no signed canonical request, timestamp/nonce validation or persistent request-id ledger.
