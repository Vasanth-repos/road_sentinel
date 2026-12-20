# Capacity planning

The model reports extrapolations, not measured scale. For `S` sources, `R` observations/source/minute and `B` metadata bytes, rate is `S*R/60` observations/sec and daily storage is `rate*B*86400`. `road_sentinel.validation.capacity_estimate` is tested with deterministic inputs. One/ten/one-hundred/one-thousand source scenarios require real load tests before support claims.
