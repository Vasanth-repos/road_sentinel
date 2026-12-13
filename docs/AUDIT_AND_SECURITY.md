# Audit and security

Dashboard mutations use backend role checks and create minimal in-memory audit records. The frontend has no credentials embedded in the bundle. Production still requires HTTPS, secure sessions, CSRF strategy, restrictive CORS, durable tamper-evident audit storage, region authorization and dependency remediation.
