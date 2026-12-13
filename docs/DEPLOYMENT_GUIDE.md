# Deployment guide

This repository is a loopback development prototype. Do not deploy publicly. Production would require HTTPS, durable RBAC/session management, PostGIS migration validation, region authorization, audit integrity, dependency remediation, authorized sources and an independent safety/privacy review.

Docker/PostGIS remains unverified because the local Docker Linux daemon is unavailable. The supported current path is native FastAPI memory mode plus Vite development server.
