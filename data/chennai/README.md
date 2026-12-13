# Chennai data pack

Collected for local, privacy-preserving prototype development on 2026-12-13. The files contain public GIS geometry and aggregate statistics only. They are not operational coverage, live traffic truth, CCTV access, or safety certification.

## Included

- `gcc_ward_boundaries.geojson`: 200 Greater Chennai Corporation ward polygons, converted from the public GCC ArcGIS layer to WGS84 GeoJSON.
- `gcc_roads.geojson`: up to 2,000 road features returned by the public GCC road service, with road/area/locality/zone/ward metadata.
- `tn_statistical_handbook_road_transport.pdf`: official Tamil Nadu Statistical Handbook road and transport section for aggregate statistics.
- `accident_summary_2023.csv`: a small derived aggregate summary from the official report; it contains no person-level or case-level information.
- `asset_availability_register.csv`: provenance and permission status for map, signboard and camera information.

## Privacy and use boundary

No raw CCTV, camera credentials, faces, number plates, vehicle trajectories, personal GPS, or individual accident records were collected. Exact CCTV inventory and digital-board inventory were not publicly verified and remain `unknown / permission_required`; they must not be inferred from map layers or procurement specifications.

GCC GIS services expose queryable public layers but do not provide a separate redistribution license in the service metadata. Keep the downloaded files for local evaluation, retain source attribution, and obtain written reuse permission before redistribution or production use. The Tamil Nadu report is an official publication; its terms and attribution requirements must be checked before redistribution.

The current obstruction MVP should use these files for road-segment association, ward/zone segmentation and map display only. Accident aggregates are context/evaluation metadata, not labels for causal prediction. Model weights remain governed by `models/MODEL_MANIFEST.md`; no new restricted road-damage or CCTV dataset was downloaded.

## Official source links

- GCC road layer: https://gisgcc.chennaicorporation.gov.in/server/rest/services/Revenue/PortalRoadsAPI/MapServer
- GCC administrative boundaries: https://gisgcc.chennaicorporation.gov.in/server/rest/services/GCCPublic/GCC_AdminBoundary/MapServer
- Tamil Nadu accident dashboard: https://tngis.tn.gov.in/apps/accident-dashboard/
- Tamil Nadu Statistical Handbook source: https://www.csaf.des.tn.gov.in/sites/default/files/2025-07/23.%20ROAD%20AND%20TRANSPORT.pdf
- NHAI VMS design/consultation reference: https://nhai.gov.in/nhai/sites/default/files/2020/Technical-Schedules.pdf
