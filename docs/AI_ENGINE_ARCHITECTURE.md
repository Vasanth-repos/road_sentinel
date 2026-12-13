# AI Engine Architecture

The AI layer is separate from FastAPI and returns standardized `DetectionFrame` objects. The pipeline is:

`HWC frame -> letterbox/normalize -> ONNX Runtime -> model adapter decode -> confidence/NMS -> DetectionFrame -> temporary tracker`

The current verified adapter is YOLOX-S ONNX. Model-specific decoding remains inside `YoloXOnnxDetector`; the backend receives no frames, identities, plates or faces. Tracking IDs are temporary, camera-local and reset at session boundaries.
