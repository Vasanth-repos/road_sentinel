# Security regression report

Command: `.venv\Scripts\python.exe -m pytest -q`
Result: **66 passed, 1 existing warning**.

New coverage includes constant-time token paths, explicit CORS, security headers and wildcard-origin rejection. Existing coverage includes unauthorized ingestion, role failures, prohibited fields, duplicate submissions, lifecycle authorization and safety controls.

Not executed: persistent revocation/replay tests, region authorization, device runtime security, trusted TLS and external penetration testing.
