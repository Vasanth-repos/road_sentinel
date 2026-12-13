# Model Selection

No final model selection is justified yet. YOLOX-S is the only downloaded artifact that successfully ran through the standardized detector interface, but its measured CPU latency was approximately 10.53 seconds per frame on the tested configuration and no annotated accuracy data was available.

YOLOX Nano/Tiny and RF-DETR Nano require separate verified export/runtime tests. A primary and fallback model must be selected only after equivalent annotated evaluation, latency, memory and licensing review.

Current comparison status:

| Candidate | Artifact | ARM64 execution | Result |
|---|---|---|---|
| YOLOX-S | official ONNX | Verified CPU | Baseline only; approximately 8.10 s/frame at best tested thread setting |
| YOLOX-Nano/Tiny | official PyTorch checkpoints | Blocked | No compatible Windows ARM64 PyTorch distribution in the selected environment |
| RF-DETR-Nano | official safetensors | Blocked | Requires a PyTorch execution path not available in the selected environment |

This is not enough evidence to select a production model.
