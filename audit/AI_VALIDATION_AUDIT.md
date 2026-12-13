# AI validation audit

The detector interface, ONNX Runtime CPU wrapper, YOLOX adapter, temporary tracker and reasoning modules exist. Current providers are CPU-only. A current YOLOX-S ONNX run on a zero frame measured median end-to-end latency 2328.29 ms, P95 2419.81 ms and 0.4295 FPS over three repetitions; accuracy is null by design.

The original synthetic run reported 31,843 detections per blank frame. Root cause was double application of sigmoid to scores already activated by the official ONNX graph. The adapter now consumes bounded score outputs directly. Focused regression passed and a repeat blank-frame benchmark returned zero detections, median end-to-end latency 84.83 ms and 11.79 FPS over three repetitions on CPU. This remains a synthetic latency result, not an accuracy or field claim. No Nano/Tiny/RF-DETR accuracy result or QNN result exists.

