# Signboard decision engine

The engine uses measurement intervals, not a legal tolerance. A speed is above the verified limit only when the lower uncertainty bound is strictly above the limit; overlap produces an uncertain/blank result. Multiple targets receive a generic limit reminder without an individualized speed. Stale, invalid, direction-mismatched, uncalibrated or unavailable inputs fail closed.

Allowlisted messages are `SLOW DOWN`, `SPEED LIMIT <verified number>`, `<measured number> | LIMIT <verified number>`, or blank. Messages expire and never retain the previous vehicle's speed.
