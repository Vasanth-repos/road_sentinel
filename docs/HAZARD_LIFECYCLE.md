# Hazard Lifecycle

Supported states:

`detected -> pending_verification -> verified -> active -> under_investigation -> resolved`

Rejection is terminal from `detected` or `pending_verification`. Expiry can occur from detected, pending verification, verified or active states. Resolved and expired are terminal in this prototype. An expired hazard cannot become resolved automatically.

Verification and resolution require role-authorized requests and a reason. Each transition stores only a minimal audit entry: action, state change, role and UTC time. No person identity or personal location is recorded.
