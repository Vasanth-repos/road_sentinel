from datetime import datetime, timedelta, timezone

import cv2
import numpy as np
import pytest
from fastapi.testclient import TestClient

from ai_engine.types import Detection, DetectionFrame
from ai_engine.motion import MotionEstimator
from ai_engine.trackers.bytetrack import ByteTracker
from app import create_app

BASE = "/api/v1/video-demo"
ADMIN = {"X-Admin-Token": "local-synthetic-admin", "X-Role": "traffic_authority_operator"}
LANE = {"points": [[200, 300], [500, 300], [500, 470], [200, 470]]}


class Clock:
    current = datetime(2026, 12, 16, tzinfo=timezone.utc)

    def now(self):
        return self.current


class FakeDetector:
    model_name = "fixture"

    def __init__(self, *args, **kwargs):
        pass

    def detect(self, image, observed_at):
        return DetectionFrame((Detection(7, "truck", .95, 320, 390, 365, 435),), observed_at, self.model_name, 1)


def jpeg(index):
    image = np.random.default_rng(index).integers(30, 220, (480, 640, 3), dtype=np.uint8)
    return cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 15])[1].tobytes()


def send(api, url, second, data):
    return api.post(f"{url}/frames/{second}", headers={**ADMIN, "Content-Type": "image/jpeg"}, content=data)


@pytest.fixture
def replay(monkeypatch):
    monkeypatch.setattr("ai_engine.detectors.yolox_onnx.YoloXOnnxDetector", FakeDetector)
    clock = Clock()
    api = TestClient(create_app(clock=clock))
    session = api.post(BASE, headers=ADMIN, json=LANE).json()["session"]
    return api, clock, f"{BASE}/{session}"


def test_access_and_bad_frames(replay):
    api, _, url = replay
    assert api.post(BASE, json=LANE).status_code == 403
    assert api.post(BASE, headers={**ADMIN, "X-Role": "auditor"}, json=LANE).status_code == 403
    assert api.post(BASE, headers=ADMIN, json={"points": [[0, 0]] * 4}).status_code == 422
    assert send(api, url, 0, b"bad").status_code == 422
    assert send(api, url, 1, jpeg(0)).status_code == 409
    assert send(api, url, 0, jpeg(0)).status_code == 200
    assert send(api, url, 1, jpeg(0)).status_code == 422
    assert api.post(url + "/verify", headers=ADMIN).status_code == 409


def test_local_association_and_expiry():
    tracker = ByteTracker(track_buffer=1)
    truck = Detection(7, "truck", .95, 100, 110, 150, 160)
    weak = Detection(7, "truck", .25, 101, 110, 151, 160)
    car = Detection(2, "car", .96, 100, 110, 150, 160)
    assert not ByteTracker().update([weak])
    initial = tracker.update([truck])[0].track_id
    assert tracker.update([weak])[0].track_id == initial
    assert not tracker.update([car])
    assert tracker.update([truck])[0].track_id == initial
    assert not tracker.update([])
    assert not tracker.update([])
    assert not tracker.update([truck])
    assert tracker.update([truck])[0].track_id != initial
    assert ByteTracker().update([truck])[0].track_id == initial


def test_returning_vehicle_has_no_continuous_stop():
    motion = MotionEstimator()
    motion.update(1, (20, 30), 0)
    motion.update(1, (40, 30), 4)
    assert motion.update(1, (20, 30), 9).stationary_duration_seconds == 0


def test_three_samples_per_second_overlay_and_evidence_reset(replay, monkeypatch):
    api, _, _ = replay
    session = api.post(BASE, headers=ADMIN, json={**LANE, "samples_per_second": 3}).json()["session"]
    url = f"{BASE}/{session}"
    detect = FakeDetector.detect

    def interrupted(self, image, observed_at):
        if observed_at == Clock.current + timedelta(seconds=8):
            return DetectionFrame((), observed_at, self.model_name, 1)
        return detect(self, image, observed_at)

    monkeypatch.setattr(FakeDetector, "detect", interrupted)
    for index in range(51):
        result = send(api, url, index, jpeg(index)).json()
        assert result["pending"] == (index == 50)
        if index == 24:
            assert not result["boxes"]
        if index == 25:
            assert result["stationary"] == 0
    assert result["second"] == 16.7
    assert result["boxes"] == [{"kind": "truck", "state": "candidate", "seconds": 8.3,
                                "box": [320, 390, 365, 435]}]
    assert api.get(BASE + "/alert").json()["event"] is None


@pytest.mark.parametrize("withdraw", ["expiry", "stop", "replacement"])
def test_verified_demo_only(replay, withdraw):
    api, clock, url = replay
    for second in range(10):
        response = send(api, url, second, jpeg(second))
        assert response.status_code == 200
        assert response.json()["pending"] == (second == 9)
    assert api.get(BASE + "/alert").json()["event"] is None
    assert api.post(url + "/verify").status_code == 403
    assert api.post(url + "/verify", headers=ADMIN).json()["event"]
    assert api.get(BASE + "/alert").json()["segment"] == "segment-anna-salai"
    assert not api.get("/api/v1/advisories").json()
    if withdraw == "expiry":
        clock.current += timedelta(seconds=120)
    elif withdraw == "replacement":
        api.post(BASE, json=LANE, headers=ADMIN)
    else:
        api.post(url + "/stop", headers=ADMIN)
    assert api.get(BASE + "/alert").json()["event"] is None
