from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

import numpy as np


@dataclass(frozen=True)
class Detection:
    class_id: int
    class_name: str
    confidence: float
    x1: float
    y1: float
    x2: float
    y2: float


@dataclass(frozen=True)
class DetectionFrame:
    detections: tuple[Detection, ...]
    observed_at: datetime
    model_name: str
    inference_ms: float


Frame = np.ndarray
