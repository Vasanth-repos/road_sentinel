# Authentication test report

- Missing/invalid source token: rejected with 401.
- Missing/invalid admin token or role: rejected with 403.
- Non-synthetic mode with placeholder credentials: rejected during configuration.
- Source/admin token comparison: constant-time comparison is used.

Prototype limitation: credentials are static environment tokens in local synthetic mode. Human login, password hashing, session expiration, refresh rotation and revocation are not implemented.
