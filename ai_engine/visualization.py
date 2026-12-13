from __future__ import annotations

import numpy as np

from .calibration import CalibrationConfig
from .reasoning import ObstructionCandidate
from .types import Detection


def render_local_debug(frame: np.ndarray, detections: tuple[Detection, ...], candidates: tuple[ObstructionCandidate, ...], calibration: CalibrationConfig, *, fps: float = 0.0, latency_ms: float = 0.0) -> np.ndarray:
    """Render an in-memory experimental view; this function never writes video to disk."""
    try:
        import cv2
    except ImportError as exc:
        raise RuntimeError("OpenCV is required for local visualization") from exc
    if not isinstance(frame, np.ndarray) or frame.ndim != 3:
        raise ValueError("frame must be a color image")
    output = frame.copy()
    sx = output.shape[1] / calibration.width
    sy = output.shape[0] / calibration.height
    for zone in calibration.zones:
        coordinates = np.array([(int(x * sx), int(y * sy)) for x, y in zone.polygon.exterior.coords], dtype=np.int32)
        color = (0, 180, 0) if zone.zone_type == "active_lane" else (150, 150, 0)
        cv2.polylines(output, [coordinates], True, color, 2)
        cv2.putText(output, zone.name, tuple(coordinates[0]), cv2.FONT_HERSHEY_SIMPLEX, .45, color, 1, cv2.LINE_AA)
    for index, detection in enumerate(detections):
        candidate = candidates[index] if index < len(candidates) else None
        color = (0, 165, 255) if candidate and candidate.classification == "potential_obstruction" else (255, 180, 0)
        box = tuple(int(value * (sx if position % 2 == 0 else sy)) for position, value in enumerate((detection.x1, detection.y1, detection.x2, detection.y2)))
        cv2.rectangle(output, box[:2], box[2:], color, 2)
        label = candidate.classification if candidate else detection.class_name
        cv2.putText(output, f"experimental | {label}", (box[0], max(18, box[1] - 5)), cv2.FONT_HERSHEY_SIMPLEX, .45, color, 1, cv2.LINE_AA)
    cv2.putText(output, f"EXPERIMENTAL  FPS {fps:.2f}  latency {latency_ms:.1f}ms", (10, 22), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 0, 255), 2, cv2.LINE_AA)
    return output

