# Database Privacy

The schema stores road-level hazard and coverage metadata only. It has no user GPS history, routes, vehicle registrations, faces, driver identities, persistent vehicle IDs or cross-camera identifiers. `authority_users` stores only a role and credential hash needed for restricted administration.

Regional advisory access must use coarse regions or tiles and avoid request logs that form travel histories. IP addresses and operational logs remain residual privacy risks and require retention limits, access controls and review before deployment.
