# AI validation audit

The detector interface, ONNX Runtime CPU wrapper, YOLOX adapter, temporary tracker and reasoning modules exist. Current providers are CPU-only. A current YOLOX-S ONNX run on a zero frame measured median end-to-end latency 2328.29 ms, P95 2419.81 ms and 0.4295 FPS over three repetitions; accuracy is null by design.

The same synthetic run reported 31,843 detections per blank frame. This is a high-priority validation defect until the exported model output contract and decode/post-processing are confirmed; it must not be interpreted as model performance. No Nano/Tiny/RF-DETR accuracy result or QNN result exists. No training-from-scratch decision is justified yet.

