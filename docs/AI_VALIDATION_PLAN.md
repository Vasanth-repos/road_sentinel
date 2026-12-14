# AI validation plan

## Current status

The YOLOX-S ONNX detector has a reproducible CPU smoke test on a synthetic blank frame. The Android application currently displays synthetic advisories and does not yet run camera inference. No real-world accuracy claim is made.

## Authorized evaluation data

Before evaluation, record the data controller, camera owner permission, retention period, access list, storage location and deletion date. Keep raw footage local to the approved evaluation environment. Do not upload raw CCTV, faces, plates, driver identities or personal GPS history.

Use separate clips for:

- normal traffic;
- active-lane stationary trucks;
- legal shoulder or roadside parking;
- congestion and temporary stops;
- night or poor visibility;
- occlusion and partial visibility.

## Ground truth

Annotate each clip with camera-local timestamps, vehicle class, bounding box, lane or road-zone membership, travel direction, stationary interval and obstruction label. A positive obstruction requires active-lane overlap and the approved stationary-duration rule. Legal parking, congestion and uncertain visibility are negative or indeterminate cases and must not be silently converted to positives.

## Metrics

Evaluate event-level precision, recall, F1, false alerts per camera-hour, detection latency, inference FPS and peak memory. Report results separately for every condition and for an unseen-location holdout. The reusable metric implementation is `ai_engine/evaluation.py`.

## Promotion gate

Do not promote a model or change safety thresholds from synthetic results. Promotion requires authorized annotated data, a frozen model/configuration hash, independent review, camera calibration evidence, privacy review, failure analysis and a documented rollback decision. QNN results remain separate from the ONNX Runtime CPU baseline.
