# Model research and benchmark plan

Research date: 2026-12-12. This review led to a limited local download of official model artifacts and an ARM64 Python installer; no dataset or CCTV footage was downloaded. Milestone 1 remains synthetic; the AI pipeline is deferred to the approved fixed-camera milestone.

## Verified sources

| Candidate | Capability and checkpoint availability | Implementation / weight licensing | Road Sentinel decision |
|---|---|---|---|
| [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX) Nano, Tiny, Small | Official repository lists Nano and Tiny light-model checkpoints and Small standard checkpoint links. The listed inputs are 416 for Nano/Tiny and 640 for Small. | Repository code is Apache-2.0. The repository exposes checkpoint links, but a separate license statement for each `.pth` weight file was not found on the verified page; confirm provenance and redistribution terms before packaging weights. | Primary benchmark candidates. Export to ONNX and use CPU first. |
| [Qualcomm Yolo-X](https://huggingface.co/qualcomm/Yolo-X) | Official Qualcomm model card provides pre-exported ONNX float/w8a16/w8a8 and QNN DLC assets, based on YOLOX Small. | Model card declares Apache-2.0 and links the original implementation license. Asset-specific redistribution terms still require checking the downloaded artifact metadata before redistribution. | Separate QNN experiment, not the default runtime. The AI Hub page currently says the model is unsupported on Compute chipsets while also listing Snapdragon X Plus 8-Core among devices; actual-device testing is required. |
| [ByteTrack](https://github.com/FoundationVision/ByteTrack) | Official repository documents use of pretrained YOLOX COCO weights for tracking workflows. It is a tracker, not a detector. | Implementation is MIT. Its referenced YOLOX weights retain the separate YOLOX checkpoint licensing uncertainty. | Use only with temporary camera-local IDs; never persist or export identity tracks. |
| [RF-DETR](https://github.com/roboflow/RF-DETR) Nano | Official package exposes `RFDETRNano`; the published table lists Nano at 384x384. | The repository states the `rfdetr` package and Nano detection model are Apache-2.0. This is the clearest license path among the comparison candidates. | Optional comparison after the YOLOX baseline. Verify ONNX/CPU export and ARM64 dependency support before adoption. |
| [RDD2022 model collection](https://huggingface.co/collections/dronefreak/rdd2022-object-detection-model-zoo) | A community Hugging Face collection of road-damage model mirrors. | Collection-level licensing is not a sufficient grant for every model or weight. Each repository, dataset, and checkpoint must be reviewed separately. | Research reference only; do not download yet. Road damage is outside the current obstruction milestone. |

## Runtime and device compatibility

- [ONNX Runtime Python guidance](https://onnxruntime.ai/docs/get-started/with-python) explicitly recommends the CPU package for Arm-based CPUs. Start with `onnxruntime`, not CUDA packages.
- [ONNX Runtime QNN guidance](https://onnxruntime.ai/docs/execution-providers/QNN-ExecutionProvider.html) supports Windows ARM64 inference with `onnxruntime-qnn` and documents Python 3.11 plus NumPy requirements. QNN models, operator coverage, SDK/runtime versions, and CPU fallback must be verified on the actual Snapdragon X Plus laptop.
- Qualcomm publishes a Yolo-X Small model page with a 640x640 input, 8.98M parameters, and downloadable ONNX/QNN assets. These are source-reported facts, not Road Sentinel performance results.
- Environment inspection: Windows 10 build 26300, ARM64 reported by the runtime, Git 2.51.2, Docker CLI 29.6.2. Python is not installed. Processor WMI inspection was denied, so the exact CPU SKU/cores remains unverified; the user-provided Snapdragon X Plus description is treated as a hypothesis until locally confirmed.

## Reproducible benchmark plan

1. Obtain written permission for a small, local, authorized evaluation set. Do not use personal footage or upload raw frames. Keep clips and annotations outside Git.
2. Use the same preprocessed frames, 416x416 for Nano/Tiny and 640x640 for Small; document letterboxing, color conversion, confidence, NMS, thread count, power mode, and runtime versions.
3. Compare YOLOX Nano, Tiny, and Small through one detector adapter. Run an optional RF-DETR Nano comparison only after its ARM64/CPU path is reproducible.
4. For each model, cold-start once, warm up 20 frames, then measure at least 300 frames per condition over repeated runs. Report median and p95 latency, FPS, peak resident memory, model load time, and CPU utilization. Never report a result if the run is incomplete.
5. Evaluate separate camera/site/day splits containing normal traffic, legal parking, congestion, stalled vehicles, night/poor visibility, and occlusion. Include hard negatives such as lay-bys and vehicles stopped outside the calibrated lane polygon.
6. Score event-level precision, recall, false alerts per camera-hour, detection latency, inference FPS, memory usage, and suppression reasons. Count an obstruction only when the safety engine confirms calibrated lane overlap, stationary duration, traffic context, evidence quality, freshness, and coverage.
7. Repeat the CPU baseline with QNN only as a separate experiment. Record provider, model format, quantization, graph fallbacks, unsupported operators, and whether CPU fallback was disabled. QNN results must not replace the CPU baseline.

No target value is an achieved result. Any future acceptance threshold must be approved before benchmarking.

The [AI City Challenge access page](https://www.aicitychallenge.org/ai-city-challenge-dataset-access/) currently says only explicitly listed datasets remain downloadable, and evaluation registration requires an institutional or non-commercial email plus organizer approval. This is not permission to use footage for Road Sentinel; privacy, terms, and local storage must still be reviewed before access.

## Modular detector and obstruction design

The future perception package should expose a detector-neutral interface: `load(model_artifact, runtime_config)`, `infer(frame) -> detections`, and `metadata()`. A detection contains only class, confidence, and bounding-box geometry. The backend consumes this interface and must not depend on YOLOX, RF-DETR, or a framework-specific tensor type.

ByteTrack receives detections and emits ephemeral track state scoped to one camera process. Track IDs are temporary implementation handles, are never sent to the backend, and are discarded when the process ends.

The obstruction reasoner combines calibrated road/lane polygons, box overlap, motion history, stationary duration, direction, traffic context, legal-parking/lay-by exclusions, image quality, and evidence freshness. Ambiguous or low-quality cases remain pending review or are suppressed; they never become confirmed public warnings automatically.

## Licensing gate

Before any model enters the repository or a distributable build, record the exact version/commit, checkpoint URL and hash, implementation license, weight license, dataset terms, third-party notices, export/runtime license, and whether commercial self-hosting is permitted. A source page that says “download” is not by itself permission to redistribute weights.
