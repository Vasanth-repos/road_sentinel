from road_sentinel.api import create_app
from road_sentinel.config import Settings
from fastapi.testclient import TestClient


ADMIN = {"X-Admin-Token": "local-synthetic-admin", "X-Role": "system_administrator"}
ANALYST = {"X-Admin-Token": "local-synthetic-admin", "X-Role": "safety_analyst"}


def test_shadow_mode_isolates_public_advisories() -> None:
    api = TestClient(create_app(settings=Settings(shadow_mode=True)))
    assert api.get("/api/v1/operations/status", headers=ADMIN).json()["shadow_mode"] is True
    assert api.get("/api/v1/advisories").json() == []


def test_emergency_stop_and_authorized_resume_are_backend_enforced() -> None:
    api = TestClient(create_app())
    stopped = api.post("/api/v1/operations/emergency-stop", headers=ADMIN, json={"scope": "global", "reason": "synthetic safety drill"})
    assert stopped.status_code == 200
    assert stopped.json()["global_public_advisories_suspended"] is True
    assert api.get("/api/v1/advisories").json() == []
    assert api.post("/api/v1/operations/resume", headers=ANALYST, json={"scope": "global", "reason": "not authorized"}).status_code == 403
    assert api.post("/api/v1/operations/resume", headers=ADMIN, json={"scope": "global", "reason": "synthetic review complete"}).status_code == 200


def test_scoped_stop_and_rollback_require_authorization() -> None:
    api = TestClient(create_app())
    request = {"scope": "source", "target_id": "synthetic-camera-1", "reason": "source health drill"}
    assert api.post("/api/v1/operations/emergency-stop", headers={**ADMIN, "X-Role": "auditor"}, json=request).status_code == 403
    assert api.post("/api/v1/operations/emergency-stop", headers={**ADMIN, "X-Role": "traffic_authority_operator"}, json=request).status_code == 200
    rollback = {"target": "model", "version": "prototype-unvalidated-rollback", "reason": "synthetic rollback drill"}
    assert api.post("/api/v1/operations/rollback", headers={**ADMIN, "X-Role": "safety_analyst"}, json=rollback).status_code == 403
    assert api.post("/api/v1/operations/rollback", headers=ADMIN, json=rollback).status_code == 200


def test_deployment_gates_default_to_not_approved() -> None:
    api = TestClient(create_app())
    gates = api.get("/api/v1/deployment/gates", headers=ANALYST)
    assert gates.status_code == 200
    assert len(gates.json()) == 10
    assert all(gate["status"] == "not_started" for gate in gates.json())
    assert api.post("/api/v1/deployment/approve", headers=ADMIN).status_code == 409
