# Hazard evaluation report

The deterministic synthetic suite covers a stationary active-lane truck, moving traffic and a stationary shoulder stop. It validates classification logic only; it is not a real-world accuracy study.

No precision, recall, F1, false-alert-per-camera-hour or field latency claim is made without annotated independent camera/site/day data. Required future reporting must include event matching rules, sample sizes, daytime/night splits, confidence intervals and CPU/memory measurements.

## Reproducible Phase 5 smoke result

Command: `python -m scripts.run_synthetic_pipeline`

| Scenario | Expected | Observed | Exported observations |
|---|---|---|---:|
| Stationary active-lane truck | potential_obstruction | potential_obstruction | 1 |
| Moving traffic | continue_observation | continue_observation | 0 |
| Legal shoulder stop | legal_or_uncertain | legal_or_uncertain | 0 |

Regression command: `python -m pytest tests -q` — 35 passed, 1 existing Starlette/httpx deprecation warning. The backend adapter integration test confirmed a synthetic observation is accepted as unverified and does not appear in advisories. These are deterministic logic tests, not field-performance measurements.
