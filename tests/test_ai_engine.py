from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
import pytest

from ai_engine.detectors import YoloXOnnxDetector
from ai_engine.preprocessing import letterbox
from ai_engine.runtimes import OnnxRuntime


def test_letterbox_returns_nchw_and_reversible_scale() -> None:
    result = letterbox(np.zeros((100, 200, 3), dtype=np.uint8))
    assert result.tensor.shape == (1, 3, 640, 640)
    assert result.scale == 3.2
    assert result.pad_y == 160


def test_invalid_frame_is_rejected() -> None:
    with pytest.raises(ValueError):
        letterbox(np.zeros((10, 10), dtype=np.uint8))


def test_yolox_s_onnx_detector_runs_on_synthetic_frame() -> None:
    detector = YoloXOnnxDetector("models/yolox_s.onnx")
    result = detector.detect(np.zeros((640, 640, 3), dtype=np.uint8), datetime(2026, 1, 1, tzinfo=timezone.utc))
    assert result.model_name == "yolox_s"
    assert result.observed_at.year == 2026
    assert result.inference_ms >= 0


def test_yolox_s_blank_frame_does_not_publish_background_detections() -> None:
    detector = YoloXOnnxDetector("models/yolox_s.onnx")
    result = detector.detect(np.zeros((640, 640, 3), dtype=np.uint8))
    assert result.detections == ()


def test_runtime_rejects_missing_model() -> None:
    with pytest.raises(FileNotFoundError):
        OnnxRuntime("models/missing.onnx")


def test_runtime_rejects_invalid_thread_count() -> None:
    with pytest.raises(ValueError):
        OnnxRuntime("models/yolox_s.onnx", intra_op_num_threads=0)


def test_model_registry_has_provenance_for_every_entry() -> None:
    registry = json.loads(Path("models/registry.json").read_text(encoding="utf-8"))
    assert registry["models"]
    for model in registry["models"]:
        assert model["name"] and model["source"] and model["version"] and model["status"]
