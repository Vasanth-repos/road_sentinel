from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
import hashlib
import time
from typing import Iterator

import numpy as np


class SourceHealth(StrEnum):
    healthy = "healthy"
    degraded = "degraded"
    unavailable = "unavailable"
    calibration_invalid = "calibration_invalid"


@dataclass(frozen=True)
class FrameQuality:
    health: SourceHealth
    blur_score: float
    brightness: float
    contrast: float
    frozen: bool
    reason_codes: tuple[str, ...] = ()


def assess_frame_quality(frame: np.ndarray, previous_digest: str | None = None) -> tuple[FrameQuality, str]:
    if not isinstance(frame, np.ndarray) or frame.ndim not in (2, 3) or frame.size == 0:
        raise ValueError("frame must be a non-empty image array")
    values = frame.astype(np.float32)
    if values.ndim == 3:
        values = values.mean(axis=2)
    gy, gx = np.gradient(values)
    blur_score = float(np.var(gx) + np.var(gy))
    brightness = float(values.mean())
    contrast = float(values.std())
    digest = hashlib.sha256(frame.tobytes()).hexdigest()
    frozen = previous_digest is not None and digest == previous_digest
    reasons: list[str] = []
    if frozen:
        reasons.append("FROZEN_FRAME")
    if blur_score < 2.0:
        reasons.append("BLURRY_FRAME")
    if brightness < 18:
        reasons.append("TOO_DARK")
    if brightness > 245:
        reasons.append("OVEREXPOSED")
    if contrast < 5:
        reasons.append("LOW_CONTRAST")
    health = SourceHealth.healthy if not reasons else SourceHealth.degraded
    if frozen:
        health = SourceHealth.unavailable
    return FrameQuality(health, blur_score, brightness, contrast, frozen, tuple(reasons)), digest


@dataclass(frozen=True)
class VideoFrame:
    image: np.ndarray
    frame_number: int
    observed_at_seconds: float


class VideoSource:
    def frames(self) -> Iterator[VideoFrame]:
        raise NotImplementedError


class OpenCVVideoSource(VideoSource):
    allowed_suffixes = {".mp4", ".avi", ".mov", ".mkv", ".webm"}

    def __init__(self, path: str | Path, sample_every: int = 1, expected_resolution: tuple[int, int] | None = None, max_timestamp_gap_seconds: float = 5.0):
        self.path = Path(path)
        if self.path.suffix.lower() not in self.allowed_suffixes:
            raise ValueError("unsupported video format")
        if not self.path.is_file():
            raise FileNotFoundError(self.path)
        if sample_every < 1:
            raise ValueError("sample_every must be positive")
        if max_timestamp_gap_seconds <= 0:
            raise ValueError("max_timestamp_gap_seconds must be positive")
        self.sample_every = sample_every
        self.expected_resolution = expected_resolution
        self.max_timestamp_gap_seconds = max_timestamp_gap_seconds

    def frames(self) -> Iterator[VideoFrame]:
        try:
            import cv2
        except ImportError as exc:
            raise RuntimeError("OpenCV is required for recorded video processing") from exc
        capture = cv2.VideoCapture(str(self.path))
        if not capture.isOpened():
            raise RuntimeError("unable to open authorized video file")
        fps = float(capture.get(cv2.CAP_PROP_FPS) or 0)
        if fps <= 0:
            fps = 1.0
        number = 0
        previous_timestamp = -1.0
        expected_width, expected_height = self.expected_resolution or (0, 0)
        try:
            while True:
                ok, frame = capture.read()
                if not ok:
                    break
                height, width = frame.shape[:2]
                if expected_width and (width, height) != (expected_width, expected_height):
                    raise RuntimeError("video resolution changed or does not match calibration")
                timestamp = number / fps
                if previous_timestamp >= 0 and timestamp - previous_timestamp > self.max_timestamp_gap_seconds:
                    raise RuntimeError("video timestamp discontinuity detected")
                previous_timestamp = timestamp
                if number % self.sample_every == 0:
                    yield VideoFrame(frame, number, timestamp)
                number += 1
        finally:
            capture.release()


@dataclass
class ProcessingMonitor:
    frames_seen: int = 0
    frames_processed: int = 0
    dropped_frames: int = 0
    total_processing_ms: float = 0.0

    def record(self, elapsed_ms: float, processed: bool = True) -> None:
        self.frames_seen += 1
        self.total_processing_ms += elapsed_ms
        if processed:
            self.frames_processed += 1
        else:
            self.dropped_frames += 1

    @property
    def fps(self) -> float:
        return 1000.0 * self.frames_processed / self.total_processing_ms if self.total_processing_ms else 0.0


def timed_call(function, *args, **kwargs):
    started = time.perf_counter()
    result = function(*args, **kwargs)
    return result, (time.perf_counter() - started) * 1000
