# Speed measurement interface

`Measurement` supports synthetic and future calibrated radar inputs: temporary ID, authorized source, km/h value, direction, UTC time, uncertainty, sensor health, calibration status, target attribution and target count. Pydantic rejects extra identity/media fields, invalid units/ranges, timezone-less timestamps and malformed values.

The current source is synthetic only. No physical radar reading or multi-target capability is claimed.
