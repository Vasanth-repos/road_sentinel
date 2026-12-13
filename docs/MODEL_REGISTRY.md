# Model Registry

The machine-readable registry is [models/registry.json](../models/registry.json). The current runnable artifact is `models/yolox_s.onnx` with a fixed `1x3x640x640` input and CPUExecutionProvider.

YOLOX Nano, Tiny and Small PyTorch checkpoints are present in the ignored local model cache but were not executed because they require a verified export/runtime path. The separate checkpoint licensing terms remain unresolved; they are not redistributed or committed.
