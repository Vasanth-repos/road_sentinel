# Hazard Detection Engine

Phase 5 implements a local, fixed-camera prototype for stationary vehicle obstruction candidates. `HazardDetectionPipeline` combines a model-neutral detection frame, temporary camera-local tracking, elapsed-time motion history, calibrated road zones, traffic context and the rule-based reasoner.

The pipeline exports only road-level metadata. Track IDs and bounding boxes remain in memory and are never included in `RoadLevelObservation`. The pipeline does not infer breakdowns, collisions, illegal parking or legally enforceable speed.

Candidate publication is temporally confirmed by `ObstructionStateMachine`; tracking loss produces no-longer-observed/expired states and never resolves a hazard. `ObservationDeduplicator` suppresses repeated road-level submissions within its bounded window.

The default model path is the existing YOLOX-S ONNX artifact with `CPUExecutionProvider`. Missing weights, unavailable source health and invalid calibration fail closed.
