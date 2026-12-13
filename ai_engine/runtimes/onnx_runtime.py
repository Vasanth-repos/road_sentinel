from __future__ import annotations

from pathlib import Path

import numpy as np
import onnxruntime as ort


class OnnxRuntime:
    def __init__(self, model_path: str | Path, providers: list[str] | None = None, intra_op_num_threads: int | None = None) -> None:
        path = Path(model_path)
        if not path.is_file() or path.stat().st_size == 0:
            raise FileNotFoundError(f"model file unavailable: {path}")
        available = ort.get_available_providers()
        selected = providers or ["CPUExecutionProvider"]
        unsupported = [provider for provider in selected if provider not in available]
        if unsupported:
            raise RuntimeError(f"unsupported execution providers: {unsupported}; available={available}")
        options = ort.SessionOptions()
        options.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        if intra_op_num_threads is not None:
            if intra_op_num_threads < 1:
                raise ValueError("intra_op_num_threads must be positive")
            options.intra_op_num_threads = intra_op_num_threads
        self.session = ort.InferenceSession(str(path), sess_options=options, providers=selected)
        inputs = self.session.get_inputs()
        if len(inputs) != 1:
            raise ValueError("detector models must expose exactly one input")
        self.input_name = inputs[0].name
        self.input_shape = tuple(inputs[0].shape)

    @property
    def providers(self) -> list[str]:
        return self.session.get_providers()

    def run(self, tensor: np.ndarray) -> list[np.ndarray]:
        if tensor.dtype != np.float32 or tensor.ndim != 4:
            raise ValueError("ONNX input must be a float32 NCHW tensor")
        return self.session.run(None, {self.input_name: tensor})
