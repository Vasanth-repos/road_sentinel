from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from app import create_app
from signboard.corridor import CorridorInput, simulate

NOW = datetime(2026, 12, 20, tzinfo=timezone.utc)


@pytest.mark.parametrize("case,text", [
    ({}, "SLOW DOWN"), ({"speed": 48}, "48  |  LIMIT 50"), ({"speed": 52}, ""),
    ({"age": -1}, ""), ({"age": 10}, ""), ({"targets": 2}, "SPEED LIMIT 50"),
    ({"record": "expired"}, ""), ({"record": "wrong_site"}, ""),
    ({"direction": "westbound"}, ""), ({"sensor": "unavailable"}, ""),
    ({"controller": False}, ""), ({"calibration": "invalid"}, ""),
    ({"network": "offline"}, "SPEED LIMIT 50"), ({"network": "offline", "record": "conflicting"}, ""),
])
def test_sign(case, text):
    result = simulate(CorridorInput(**case), NOW)
    assert result.board.message == text
    assert result.synthetic and result.board.synthetic


def test_crossing_and_expiry():
    baseline = simulate(CorridorInput(age=9), NOW)
    assert baseline.board.valid_until == NOW + timedelta(seconds=1)
    assert baseline == simulate(CorridorInput(age=9), NOW)
    for site in baseline.stations:
        for batch in (site.before, site.after):
            assert batch.within + batch.above + batch.uncertain == batch.samples == 60
    crossing = baseline.stations[-1]
    assert crossing.after.p85 < crossing.before.p85
    rebound = simulate(CorridorInput(scenario="rebound"), NOW).stations
    assert rebound[1].after.p85 < rebound[1].before.p85
    assert rebound[2].after.p85 >= rebound[2].before.p85
    assert simulate(CorridorInput(scenario="missing"), NOW).stations[-1].after.p85 is None
    assert not simulate(CorridorInput(record="expired"), NOW).stations


def test_local_demo_only():
    api = TestClient(create_app())
    path = "/api/v1/dashboard/corridor-demo"
    headers = {"X-Admin-Token": "local-synthetic-admin", "X-Role": "traffic_authority_operator"}
    assert api.post(path, json={}).status_code == 403
    assert api.post(path, headers={**headers, "X-Role": "auditor"}, json={}).status_code == 403
    assert api.post(path, headers=headers, json={"plate": "invalid"}).status_code == 422
    assert api.post(path, headers=headers, json={"speed": -1}).status_code == 422
    assert api.post(path, headers=headers, json={}).json()["board"]["message"] == "SLOW DOWN"
    assert api.get("/api/v1/dashboard/speed-analytics", headers=headers).json()["total_measurements"] == 0
    assert api.get("/api/v1/advisories").json() == []


def test_mobile_preview_is_local_minimal_and_expires():
    from unittest.mock import Mock

    clock = Mock()
    clock.now.return_value = NOW
    app = create_app(clock=clock)
    api = TestClient(app)
    path = "/api/v1/corridor-demo/preview"
    assert TestClient(app, client=("192.0.2.1", 1234)).get(path).status_code == 403
    assert api.get(path).json()["warning_ms"] == 0

    def submit(**case):
        headers = {"X-Admin-Token": "local-synthetic-admin", "X-Role": "traffic_authority_operator"}
        assert api.post("/api/v1/dashboard/corridor-demo", headers=headers, json=case).status_code == 200
        return api.get(path).json()["warning_ms"]

    for case in (dict(direction="westbound"), dict(speed=48), dict(targets=2), dict(network="offline"),
                 dict(sensor="unavailable"), dict(record="expired"), dict(age=10)):
        assert 0 < submit() <= 8000
        assert submit(**case) == 0
    assert 0 < submit(age=9) <= 1000
    clock.now.return_value = NOW + timedelta(seconds=1)
    response = api.get(path)
    assert response.headers["cache-control"] == "no-store"
    assert response.json() == {"synthetic": True, "corridor": "village-east-v1",
                               "direction": "eastbound", "warning_ms": 0}
    assert submit() > 0
    clock.now.return_value = NOW
    assert api.get(path).json()["warning_ms"] == 0
    assert api.get("/api/v1/advisories").json() == []
