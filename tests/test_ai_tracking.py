from ai_engine.trackers import TemporaryTracker
from ai_engine.types import Detection


def detection(x: float) -> Detection:
    return Detection(7, "truck", 0.9, x, 10, x + 20, 30)


def test_tracker_ids_are_camera_local_and_resettable() -> None:
    tracker = TemporaryTracker()
    first = tracker.update((detection(10),))
    second = tracker.update((detection(11),))
    assert first[0].track_id == second[0].track_id == 1
    tracker.reset()
    assert tracker.update((detection(11),))[0].track_id == 1
