# Known limitations

- The synthetic suite is not evidence of real-world reliability.
- YOLOX-S CPU latency from the prior phase is not real-time suitable evidence.
- ByteTrack is represented by a bounded local IoU tracker; a production ByteTrack integration needs an approved benchmark and review.
- No real annotated fixed-camera dataset is present.
- No QNN/NPU result is available.
- Camera movement, calibration drift, occlusion and timestamp faults need site-specific validation.
- The current road-level observation adapter does not claim verified geographic truth.
- Thresholds are prototypes, not safety-certified values.
# Phase 10 deployment limitations

- Shadow mode and emergency stop are verified only in the local software control plane.
- Disconnected physical devices cannot be stopped instantaneously by this backend.
- No real camera, radar, signboard, field footage, independent ground truth or public-road permission is available.
- Production TLS, managed secrets, replay protection, region authorization, immutable audit and backup recovery are not verified.
- No crash reduction, generalization, legal compliance or pilot impact result is claimed.
