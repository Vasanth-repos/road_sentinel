from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from app import create_app
def test_authorized_verification_makes_current_hazard_eligible() -> None:
    app = create_app()
    api = TestClient(app)
    now = datetime.now(timezone.utc)
    payload = {"event_id": "e2e-verification", "hazard_type": "stationary_vehicle_obstruction", "segment_id": "segment-1", "source_id": "synthetic-camera-1", "latitude": 13.0358, "longitude": 80.2447, "direction": "eastbound", "road_zone": "active-lane", "severity": "high", "detection_confidence": 0.92, "evidence_summary": "synthetic stationary active lane evidence", "observed_at": now.isoformat(), "expires_at": (now + timedelta(minutes=10)).isoformat(), "source_health": "healthy", "coverage_status": "monitored", "verification_status": "unverified"}
    created = api.post("/api/v1/observations", headers={"X-Source-Token": "local-synthetic-source"}, json=payload)
    assert created.status_code == 201
    verified = api.post("/api/v1/hazards/e2e-verification/verify", headers={"X-Admin-Token": "local-synthetic-admin", "X-Role": "traffic_authority_operator"}, json={"reason": "simulated independent review"})
    assert verified.status_code == 200
    assert verified.json()["assurance"]["eligible_for_publication"] is True
    assert len(api.get("/api/v1/advisories").json()) == 1
