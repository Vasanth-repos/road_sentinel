from fastapi.testclient import TestClient

from app import create_app


def client() -> TestClient:
    return TestClient(create_app())


def headers(role: str) -> dict[str, str]:
    return {"X-Admin-Token": "local-synthetic-admin", "X-Role": role}


def test_dashboard_rejects_missing_authorization() -> None:
    response = client().get("/api/v1/dashboard/summary")
    assert response.status_code == 403


def test_dashboard_summary_is_authorized_and_synthetic_labelled() -> None:
    response = client().get("/api/v1/dashboard/summary", headers=headers("safety_analyst"))
    assert response.status_code == 200
    assert response.json()["synthetic_data"] is True
    assert "data_freshness" in response.json()


def test_maintenance_task_role_and_audit_access() -> None:
    app_client = TestClient(create_app(seed_demo=True))
    hazard = app_client.get("/api/v1/hazards").json()[0]
    endpoint = "/api/v1/dashboard/tasks"
    auth = headers("maintenance_coordinator")
    payload = {"hazard_id": hazard["hazard_id"], "road_segment_id": hazard["segment_id"], "category": "field_inspection"}
    assert app_client.post(endpoint, headers=auth, json={**payload, "hazard_id": "unknown"}).status_code == 404
    assert app_client.post(endpoint, headers=auth, json={**payload, "road_segment_id": "other"}).status_code == 422
    created = app_client.post(endpoint, headers=auth, json=payload)
    assert created.status_code == 201
    task_id = created.json()["task_id"]
    forbidden = app_client.patch(f"/api/v1/dashboard/tasks/{task_id}", headers=headers("safety_analyst"), json={"state": "acknowledged", "progress_note": "reviewed"})
    assert forbidden.status_code == 403
    updated = app_client.patch(f"/api/v1/dashboard/tasks/{task_id}", headers=headers("maintenance_coordinator"), json={"state": "under_investigation", "progress_note": "team acknowledged"})
    assert updated.status_code == 200
    audit = app_client.get("/api/v1/dashboard/audit", headers=headers("auditor"))
    assert audit.status_code == 200
    assert any(row["action_type"] == "task_created" and row["record_id"] == task_id for row in audit.json())


def test_speed_aggregate_stores_counts_without_individual_measurements() -> None:
    app_client = client()
    response = app_client.post("/api/v1/signboard/aggregates", headers={"X-Source-Token": "local-synthetic-source"}, json={"source_id": "synthetic-signboard-sensor", "outcome": "above_verified_speed_limit", "synthetic": True})
    assert response.status_code == 202
    summary = app_client.get("/api/v1/dashboard/speed-analytics", headers=headers("safety_analyst"))
    assert summary.status_code == 200
    assert summary.json()["above_limit"] == 1
    assert "measurement_id" not in summary.text


def test_seeded_demo_populates_all_dashboard_sections() -> None:
    app_client = TestClient(create_app(seed_demo=True))
    summary = app_client.get("/api/v1/dashboard/summary", headers=headers("traffic_authority_operator"))
    assert summary.status_code == 200
    body = summary.json()
    assert body["synthetic_data"] is True
    assert all(body["counts"][state] >= 1 for state in ("detected", "pending_verification", "verified", "active", "under_investigation", "resolved", "expired", "rejected"))
    assert len(body["coverage"]) == 4
    assert len(body["recent_activity"]) >= 4

    queue = app_client.get("/api/v1/dashboard/verification-queue", headers=headers("traffic_authority_operator"))
    assert queue.status_code == 200 and len(queue.json()) >= 2

    tasks = app_client.get("/api/v1/dashboard/tasks", headers=headers("traffic_authority_operator"))
    assert tasks.status_code == 200 and len(tasks.json()) == 3

    audit = app_client.get("/api/v1/dashboard/audit", headers=headers("auditor"))
    assert audit.status_code == 200 and len(audit.json()) >= 5

    speed = app_client.get("/api/v1/dashboard/speed-analytics", headers=headers("safety_analyst"))
    assert speed.status_code == 200 and speed.json()["total_measurements"] == 142

