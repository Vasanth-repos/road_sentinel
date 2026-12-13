# Motion estimation

`MotionEstimator` records bounded `(timestamp, contact-point)` samples per temporary track. Stationary duration is elapsed timestamp time, never frame count. States are moving, slowing, temporarily stopped, persistently stationary or uncertain. Tracking instability, invalid time intervals and insufficient history produce uncertainty.

Pixel displacement is not a speed measurement. Thresholds are prototype parameters requiring field validation.
