# Continuous improvement plan

This plan is proposed, not an active automatic learning system.

1. Close the previous-phase readiness blockers, beginning with migration revision persistence.
2. Freeze and record a reproducible baseline: code, runtime, model/checkpoint hashes, dataset permissions, calibration and policy versions.
3. Evaluate approved synthetic and permissioned real data separately using event-level precision, recall, false alerts per camera-hour, detection delay, duplicate rate, resource use and failure behaviour.
4. Register drift indicators as investigation signals only; do not treat unlabelled distribution change as accuracy proof.
5. Compare a candidate against the approved champion in an isolated environment using identical inputs and immutable safety gates.
6. Require independent review and explicit approval before any controlled rollout. Retain rollback metadata and the prior approved version.

No automatic retraining, threshold mutation, model promotion, public warning or raw-footage upload is permitted by this plan.
