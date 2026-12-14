# Integration report

Verified locally:

- Uvicorn startup on `http://127.0.0.1:8000`.
- `GET /health` returned `{"status":"ok"}`.
- `GET /ready` returned `{"status":"ready","storage":"memory"}`.
- `GET /docs` returned HTTP 200.
- Synthetic backend, assurance, lifecycle, dashboard and signboard flows are covered by repository tests.

PostGIS isolated verification now covers migration, revision persistence, repository CRUD/duplicate handling and survival after a container restart. Not end-to-end verified: main-database migration history, durable dashboard records, Android runtime synchronization, real approved video, device voice output and external authority integration. Therefore the essential workflow remains a controlled prototype demonstration.
