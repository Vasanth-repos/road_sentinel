from __future__ import annotations

import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from ..preprocessing import letterbox
from ..runtimes import OnnxRuntime
from ..types import Detection, DetectionFrame

COCO_CLASSES = ("person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck")
RELEVANT_CLASSES = {"person", "bicycle", "car", "motorcycle", "bus", "truck"}


def _iou(box: np.ndarray, boxes: np.ndarray) -> np.ndarray:
    left = np.maximum(box[0], boxes[:, 0])
    top = np.maximum(box[1], boxes[:, 1])
    right = np.minimum(box[2], boxes[:, 2])
    bottom = np.minimum(box[3], boxes[:, 3])
    intersection = np.maximum(0, right - left) * np.maximum(0, bottom - top)
    area = (box[2] - box[0]) * (box[3] - box[1])
    areas = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
    return intersection / np.maximum(area + areas - intersection, 1e-6)


def _nms(boxes: np.ndarray, scores: np.ndarray, threshold: float) -> list[int]:
    keep: list[int] = []
    order = scores.argsort()[::-1]
    while order.size:
        index = int(order[0])
        keep.append(index)
        if order.size == 1:
            break
        order = order[1:][_iou(boxes[index], boxes[order[1:]]) < threshold]
    return keep


class YoloXOnnxDetector:
    def __init__(self, model_path: str | Path, confidence_threshold: float = 0.25, nms_threshold: float = 0.65, intra_op_num_threads: int | None = None, *, raw_bgr: bool = False) -> None:
        self.raw_bgr = raw_bgr
        self.model_name = Path(model_path).stem
        self.runtime = OnnxRuntime(model_path, intra_op_num_threads=intra_op_num_threads)
        shape = self.runtime.input_shape
        if len(shape) != 4 or shape[1:3] != (3, 640) or shape[3] != 640:
            raise ValueError(f"unsupported YOLOX input shape: {shape}")
        self.confidence_threshold = confidence_threshold
        self.nms_threshold = nms_threshold

    def detect(self, frame: np.ndarray, observed_at: datetime | None = None) -> DetectionFrame:
        prepared = letterbox(frame, (640, 640))
        started = time.perf_counter()
        tensor = prepared.tensor
        if self.raw_bgr:
            tensor = np.ascontiguousarray(tensor[:, ::-1] * 255.0)
        raw = self.runtime.run(tensor)[0][0]
        inference_ms = (time.perf_counter() - started) * 1000
        outputs = raw.copy()
        grids, strides = [], []
        for stride in (8, 16, 32):
            height = width = 640 // stride
            y, x = np.meshgrid(np.arange(height), np.arange(width), indexing="ij")
            grids.append(np.stack((x, y), axis=-1).reshape(-1, 2))
            strides.append(np.full((height * width, 1), stride))
        grid = np.concatenate(grids).astype(np.float32)
        stride = np.concatenate(strides).astype(np.float32)
        outputs[:, :2] = (outputs[:, :2] + grid) * stride
        outputs[:, 2:4] = np.exp(outputs[:, 2:4]) * stride
        objectness = outputs[:, 4].clip(0.0, 1.0)
        class_scores = outputs[:, 5:].clip(0.0, 1.0)
        boxes = np.column_stack((outputs[:, 0] - outputs[:, 2] / 2, outputs[:, 1] - outputs[:, 3] / 2, outputs[:, 0] + outputs[:, 2] / 2, outputs[:, 1] + outputs[:, 3] / 2))
        scale, pad_x, pad_y = prepared.scale, prepared.pad_x, prepared.pad_y
        boxes[:, [0, 2]] = (boxes[:, [0, 2]] - pad_x) / scale
        boxes[:, [1, 3]] = (boxes[:, [1, 3]] - pad_y) / scale
        boxes[:, [0, 2]] = boxes[:, [0, 2]].clip(0, frame.shape[1])
        boxes[:, [1, 3]] = boxes[:, [1, 3]].clip(0, frame.shape[0])
        detections: list[Detection] = []
        for class_id in range(class_scores.shape[1]):
            class_name = COCO_CLASSES[class_id] if class_id < len(COCO_CLASSES) else str(class_id)
            if class_name not in RELEVANT_CLASSES:
                continue
            scores = objectness * class_scores[:, class_id]
            selected = np.flatnonzero(scores >= self.confidence_threshold)
            for index in _nms(boxes[selected], scores[selected], self.nms_threshold):
                original = int(selected[index])
                detections.append(Detection(class_id, class_name, float(scores[original]), *map(float, boxes[original])))
        return DetectionFrame(tuple(detections), observed_at or datetime.now(timezone.utc), self.model_name, inference_ms)
