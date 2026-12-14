# AI validation report

The YOLOX ONNX CPU adapter loads and has synthetic blank-frame regression coverage. Existing synthetic reasoning scenarios distinguish active-lane obstruction from moving traffic and legal/shoulder stopping.

No real-scene precision, recall, mAP, false alerts per camera-hour, confidence interval, night/occlusion robustness or accident-reduction result is available. Synthetic frames cannot establish those metrics. QNN/NPU execution is not claimed. Model promotion is blocked pending approved weights, licensing evidence and independently annotated data.
