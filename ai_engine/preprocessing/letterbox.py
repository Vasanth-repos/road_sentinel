from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class LetterboxResult:
    tensor: np.ndarray
    scale: float
    pad_x: float
    pad_y: float


def _resize(image: np.ndarray, width: int, height: int) -> np.ndarray:
    y = np.linspace(0, image.shape[0] - 1, height).astype(np.int32)
    x = np.linspace(0, image.shape[1] - 1, width).astype(np.int32)
    return image[y][:, x]


def letterbox(image: np.ndarray, size: tuple[int, int] = (640, 640)) -> LetterboxResult:
    if not isinstance(image, np.ndarray) or image.ndim != 3 or image.shape[2] != 3 or image.shape[0] <= 0 or image.shape[1] <= 0:
        raise ValueError("frame must be a non-empty HWC three-channel image")
    target_w, target_h = size
    scale = min(target_w / image.shape[1], target_h / image.shape[0])
    resized_w = max(1, round(image.shape[1] * scale))
    resized_h = max(1, round(image.shape[0] * scale))
    resized = _resize(image, resized_w, resized_h)
    canvas = np.full((target_h, target_w, 3), 114, dtype=np.uint8)
    pad_x = (target_w - resized_w) / 2
    pad_y = (target_h - resized_h) / 2
    left, top = round(pad_x), round(pad_y)
    canvas[top:top + resized_h, left:left + resized_w] = resized.astype(np.uint8)
    tensor = canvas[:, :, ::-1].transpose(2, 0, 1).astype(np.float32)[None] / 255.0
    return LetterboxResult(tensor=tensor, scale=scale, pad_x=pad_x, pad_y=pad_y)
