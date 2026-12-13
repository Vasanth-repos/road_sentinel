# Hazard reasoning

The reasoner uses detection confidence, tracking/motion stability, elapsed stationary duration, active-lane membership, exclusion zones, camera health and traffic context. It emits a classification, evidence quality, uncertainty score, reason codes, explanation and recommended action.

The score is an uncertainty indicator, not a calibrated probability. Detection confidence alone never authorizes a public advisory. Only the existing Safety Assurance Engine and authorized verification can publish a backend hazard.
