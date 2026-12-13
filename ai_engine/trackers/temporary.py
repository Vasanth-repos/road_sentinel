from __future__ import annotations

from dataclasses import dataclass

from ..types import Detection


@dataclass(frozen=True)
class TemporaryTrack:
    track_id: int
    detection: Detection


class TemporaryTracker:
    """Camera-local, session-local IoU tracker; IDs are never persisted or shared."""

    def __init__(self, iou_threshold: float = 0.3) -> None:
        self.iou_threshold = iou_threshold
        self._next_id = 1
        self._previous: list[TemporaryTrack] = []

    @staticmethod
    def _iou(left: Detection, right: Detection) -> float:
        x1, y1 = max(left.x1, right.x1), max(left.y1, right.y1)
        x2, y2 = min(left.x2, right.x2), min(left.y2, right.y2)
        intersection = max(0, x2 - x1) * max(0, y2 - y1)
        left_area = max(0, left.x2 - left.x1) * max(0, left.y2 - left.y1)
        right_area = max(0, right.x2 - right.x1) * max(0, right.y2 - right.y1)
        return intersection / max(left_area + right_area - intersection, 1e-6)

    def update(self, detections: tuple[Detection, ...]) -> tuple[TemporaryTrack, ...]:
        tracks: list[TemporaryTrack] = []
        used: set[int] = set()
        for detection in detections:
            matches = [(self._iou(previous.detection, detection), previous.track_id) for previous in self._previous if previous.track_id not in used and previous.detection.class_id == detection.class_id]
            matches.sort(reverse=True)
            if matches and matches[0][0] >= self.iou_threshold:
                track_id = matches[0][1]
                used.add(track_id)
            else:
                track_id = self._next_id
                self._next_id += 1
            tracks.append(TemporaryTrack(track_id, detection))
        self._previous = tracks
        return tuple(tracks)

    def reset(self) -> None:
        self._previous = []
        self._next_id = 1
