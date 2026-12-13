# Failure mode analysis

| Failure | Consequence | Current mitigation | Residual status |
|---|---|---|---|
| missed obstruction | late/no advisory | conservative validation and human verification | field validation required |
| false/direction warning | distraction or wrong action | direction/coverage/freshness gates | independent review required |
| stale/invalid calibration | wrong lane/distance | calibration expiry policy | physical protocol only |
| camera/radar outage | unsupported claim | source-health and fail-closed controls | hardware test blocked |
| GPS ambiguity | irrelevant mobile message | local accuracy/direction checks | device testing pending |
| unauthorized command | unsafe publication | RBAC and emergency stop | security review required |
| privacy leakage | personal harm | no identity/GPS/raw video export | DPIA/legal review required |

No numerical probabilities are invented. Critical residual risks block deployment.
