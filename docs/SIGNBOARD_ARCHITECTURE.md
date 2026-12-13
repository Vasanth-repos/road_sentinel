# Anonymous speed feedback architecture

Phase 8 is software-only. A model-independent `Measurement` enters local validation, verified speed-limit data is checked, uncertainty-aware compliance is evaluated, and `SignboardDecisionEngine` emits an allowlisted `SignboardMessage`. `DisplayController` is hardware-neutral and local; it has heartbeat, expiry and blank safe state behavior.

No registration, photograph, face, persistent vehicle ID, cross-camera identity or enforcement path exists. Synthetic measurements are explicitly marked and cannot enter the hazard/advisory API.
