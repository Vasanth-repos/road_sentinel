# Risk register

| Risk | Consequence | Mitigation | Residual status |
|---|---|---|---|
| Missed/false hazard | Unsafe or distracting response | temporal evidence, assurance gate, verification | Field validation required |
| Wrong road/direction | Irrelevant advisory | geospatial ambiguity suppression | Real geometry/device tests pending |
| Stale advisory | Misleading warning | expiry, freshness, cache validity | Persistence tests pending |
| GPS uncertainty | Wrong mobile relevance | accuracy threshold and suppression | Device tests pending |
| Sensor/calibration failure | Incorrect sign message | blank/generic fallback | Hardware validation pending |
| Unauthorized action | Incorrect publication/resolution | backend RBAC and audit | Production auth review pending |
| Privacy leakage | Personal surveillance | road-level metadata and aggregate-only speed | Deployment review pending |
| Dependency vulnerability | Attack surface | audit and pinning | 8 npm findings unresolved |
