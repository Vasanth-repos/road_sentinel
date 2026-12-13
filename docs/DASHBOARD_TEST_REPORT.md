# Dashboard test report

- Backend regression: 53 tests passed, 1 existing Starlette/httpx warning.
- Frontend `npm run build`: passed with strict TypeScript and Vite.
- Loopback smoke test: Vite returned HTTP 200; FastAPI `/health` returned 200; authorized dashboard summary returned 200 with `synthetic_data=true`.
- Frontend tests and browser/device interaction: not yet executed; no browser automation connector or real dashboard data source was available.
- npm audit reported 8 vulnerabilities (3 moderate, 2 high, 3 critical); no force upgrade was applied.
