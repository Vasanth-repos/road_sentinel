# Troubleshooting

- Backend unavailable: run `scripts\start.ps1`, then `scripts\check_health.ps1`.
- Dashboard unauthorized: use the local demo token and an allowed role; no token is bundled.
- Docker/PostGIS unavailable: use memory mode and record the database criterion as blocked.
- Android APK cannot install: no device is connected; use the generated APK only on an authorized compatible device.
- Signboard output blank: check calibration, sensor health, freshness, target count and verified speed limit; blank is the intended conservative state.
- npm audit warnings: do not use `npm audit fix --force` without dependency review.
