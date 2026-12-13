# Safety Assurance Engine

`SafetyAssuranceEngine` returns `eligible_for_publication`, `decision_status`, machine-readable `reason_codes`, a human explanation and an evaluation timestamp.

The gates are: authorized source, healthy source, sufficient evidence, configurable confidence threshold, valid coordinates, known direction, road segment/zone presence, timestamp freshness and validity, monitored coverage, verified status and duplicate detection. AI confidence is one input only and is never proof of a real hazard.

Prototype defaults are a 0.75 confidence minimum, a 24-hour observation age limit and a 24-hour maximum validity window. These thresholds are engineering defaults, not validated real-world safety thresholds.

Suppressed observations remain available for restricted review; they never appear in `/api/v1/advisories`. Unknown coverage is explicitly not safe coverage. Expiry suppresses publication and transitions a live record to `expired`; it never implies resolution.
