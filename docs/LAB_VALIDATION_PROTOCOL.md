# Laboratory validation protocol

Use only synthetic data or authorized recorded footage. Freeze software, model, calibration and fixture versions. Test normal traffic, legal parking, congestion, temporary stops, stationary obstructions, night, rain/low visibility, occlusion, camera vibration, source/network failure and stale data.

Record inputs, ground truth, event matching rules, precision/recall/F1, false alerts per camera-hour, delay, lane errors, duplicates, uncertainty and availability. Laboratory results must not be presented as field effectiveness. The reproducible synthetic runner is `scripts/run_synthetic_pipeline.py`; Phase 10 control tests are in `tests/test_phase10_controls.py`.
