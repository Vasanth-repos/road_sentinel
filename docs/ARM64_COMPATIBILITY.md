# ARM64 Compatibility

Verified:

- Windows ARM64 and Python 3.13.12 ARM64.
- ONNX Runtime 1.24.4 ARM64 wheel.
- ONNX 1.20.1 ARM64 wheel.
- NumPy 2.5.5, Shapely 2.2.0 and PyProj 3.7.2 ARM64 wheels.
- YOLOX-S ONNX model loading and CPU inference.
- Available ONNX Runtime providers: `AzureExecutionProvider`, `CPUExecutionProvider`.

Not available or not verified:

- Qualcomm QNN Execution Provider/NPU.
- OpenCV installation.
- Exact CPU core/RAM/storage values; restricted WMI/PowerShell reporting returned no values.
- YOLOX Nano/Tiny export execution.

CUDA is not assumed or used.
