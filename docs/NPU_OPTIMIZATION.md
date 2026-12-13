# NPU Optimization

QNN/NPU benchmarking is deferred. `onnxruntime.get_available_providers()` returned only Azure and CPU providers; no QNN provider was available. No NPU performance or quantization claim is made.

The next safe experiment requires a Qualcomm-supported Windows ARM64 QNN package, a verified model/operator compatibility report and an actual device execution trace. CPU remains the reproducible baseline.
