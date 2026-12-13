# Authority dashboard architecture

`dashboard/` is a strict TypeScript/Vite React prototype. `ApiClient` sends role/token headers to backend-enforced endpoints; React Query performs bounded polling and marks failures instead of showing stale live data. MapLibre renders a local GeoJSON road surface with no external tile source in this prototype.
