# Security remediation report

Implemented: constant-time token comparison; explicit local CORS origins; wildcard rejection; non-credentialed CORS; allowlisted methods/headers; and `nosniff`, frame, referrer and Permissions-Policy response headers.

Not implemented because they require approved identity/storage architecture: password login, refresh-token rotation, persistent revocation, signed machine requests, region identity, mTLS and trusted production TLS.
