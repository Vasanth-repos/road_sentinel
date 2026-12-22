from __future__ import annotations

from datetime import datetime, timedelta, timezone


def synthetic_observations(now: datetime | None = None) -> dict[str, dict[str, object]]:
    current = (now or datetime(2026, 1, 1, 12, tzinfo=timezone.utc)).astimezone(timezone.utc)

    def base(event_id: str, **updates: object) -> dict[str, object]:
        value: dict[str, object] = {
            "event_id": event_id,
            "hazard_type": "stationary_vehicle_obstruction",
            "segment_id": "synthetic-segment-42",
            "source_id": "synthetic-camera-1",
            "latitude": 11.0168,
            "longitude": 76.9558,
            "direction": "northbound",
            "road_zone": "lane-1",
            "severity": "high",
            "detection_confidence": 0.92,
            "evidence_summary": "Synthetic fixed-camera evidence shows a truck blocking lane 1.",
            "observed_at": current.isoformat(),
            "expires_at": (current + timedelta(minutes=30)).isoformat(),
            "source_health": "healthy",
            "coverage_status": "monitored",
            "verification_status": "verified",
            "schema_version": "1.0",
        }
        value.update(updates)
        return value

    return {
        "stationary_truck": base("synthetic-truck-obstruction"),
        "legal_parking": base("synthetic-legal-parking", road_zone="lay-by", severity="low", evidence_summary="Synthetic evidence shows a vehicle fully inside a legal lay-by.", verification_status="unverified"),
        "normal_congestion": base("synthetic-congestion", severity="low", detection_confidence=0.55, evidence_summary="Synthetic frames show normal moving congestion.", verification_status="unverified"),
        "temporary_stop": base("synthetic-temporary-stop", severity="medium", verification_status="unverified"),
        "duplicate_observation": base("synthetic-duplicate"),
        "low_confidence": base("synthetic-low-confidence", detection_confidence=0.40),
        "expired_hazard": base("synthetic-expired", expires_at=(current - timedelta(seconds=1)).isoformat()),
        "incorrect_direction": base("synthetic-direction-unknown", direction="unknown"),
        "unhealthy_camera": base("synthetic-unhealthy-camera", source_health="unavailable"),
        "unauthorized_source": base("synthetic-unauthorized-source", source_id="unapproved-camera"),
        "invalid_coordinates": base("synthetic-invalid-coordinates", latitude=95.0, longitude=200.0),
        "unknown_coverage": base("synthetic-unknown-coverage", coverage_status="unknown_coverage"),
        "resolution_candidate": base("synthetic-resolution", verification_status="unverified"),
    }


def seed_demo_state(*, repository, service, dashboard_store, now: datetime) -> None:
    """Populate realistic synthetic demo data for local in-memory dashboard inspection."""
    from .dashboard import MaintenanceTaskCreate, MaintenanceTaskUpdate
    from .lifecycle import transition
    from .models import CoverageRecord, CoverageState, HazardLifecycle, Observation, SourceHealth, TransitionRequest

    def make_obs(
        event_id: str,
        segment_id: str,
        source_id: str,
        lat: float,
        lon: float,
        direction: str,
        severity: str,
        confidence: float,
        summary: str,
        *,
        observed_offset_min: int = -10,
        expires_offset_min: int = 12 * 60,
        source_health: str = "healthy",
        coverage_status: str = "monitored",
        verification_status: str = "unverified",
    ) -> Observation:
        return Observation.model_validate({
            "event_id": event_id,
            "hazard_type": "stationary_vehicle_obstruction",
            "segment_id": segment_id,
            "source_id": source_id,
            "latitude": lat,
            "longitude": lon,
            "direction": direction,
            "road_zone": "active-lane-1",
            "severity": severity,
            "detection_confidence": confidence,
            "evidence_summary": summary,
            "observed_at": (now + timedelta(minutes=observed_offset_min)).isoformat(),
            "expires_at": (now + timedelta(minutes=expires_offset_min)).isoformat(),
            "source_health": source_health,
            "coverage_status": coverage_status,
            "verification_status": verification_status,
            "schema_version": "1.0",
        })

    # 1. Hazards across lifecycle states (active, pending_verification, resolved, expired)
    active_obs = make_obs(
        "demo-chn-active-1", "NH-48-Guindy", "synthetic-camera-1",
        13.0126, 80.2248, "eastbound", "high", 0.93,
        "Synthetic fixed-camera detection: stationary truck in left active lane.",
        observed_offset_min=-12, expires_offset_min=45,
    )
    service.ingest(active_obs)
    verified_active = service.verify("demo-chn-active-1", TransitionRequest(reason="Synthetic demo: operator verified lane obstruction."), "traffic_authority_operator")
    repository.update(transition(verified_active, HazardLifecycle.active, action="publish_warning", actor_role="system", now=now))

    pending_cgl = make_obs(
        "demo-cgl-pending-1", "NH-45-Singaperumal-Koil", "synthetic-camera-1",
        12.7612, 80.0041, "southbound", "high", 0.89,
        "Synthetic fixed-camera detection: unplanned heavy vehicle stopped on carriageway.",
        observed_offset_min=-6, expires_offset_min=40,
    )
    service.ingest(pending_cgl)

    pending_tlr = make_obs(
        "demo-tlr-pending-2", "NH-48-Poonamallee", "synthetic-camera-1",
        13.0492, 80.0956, "westbound", "medium", 0.82,
        "Synthetic fixed-camera detection: stationary vehicle near roadworks taper.",
        observed_offset_min=-4, expires_offset_min=35,
    )
    service.ingest(pending_tlr)

    resolved_obs = make_obs(
        "demo-tdv-resolved-1", "NH-32-Tindivanam", "synthetic-camera-1",
        12.2305, 79.6552, "southbound", "high", 0.91,
        "Synthetic fixed-camera detection: stopped tanker cleared after patrol response.",
        observed_offset_min=-45, expires_offset_min=20,
    )
    service.ingest(resolved_obs)
    service.verify("demo-tdv-resolved-1", TransitionRequest(reason="Synthetic demo: verified prior to clearance."), "traffic_authority_operator")
    service.resolve("demo-tdv-resolved-1", TransitionRequest(reason="Synthetic demo: lane confirmed clear."), "traffic_authority_operator")

    expired_obs = make_obs(
        "demo-kpm-expired-1", "SH-48-Walajabad", "synthetic-camera-1",
        12.7966, 79.8214, "eastbound", "medium", 0.84,
        "Synthetic fixed-camera detection: observation window expired without resolution.",
        observed_offset_min=-90, expires_offset_min=-5,
        verification_status="verified",
    )
    service.ingest(expired_obs)

    # Additional synthetic lifecycle records so Safety analytics shows rich distribution across all states
    for idx, (seg, lat, lon, dir_) in enumerate((
        ("NH-48-Sriperumbudur", 12.9674, 79.9419, "westbound"),
        ("NH-45-Tambaram", 12.9249, 80.1180, "southbound"),
    ), start=1):
        rec = service.ingest(make_obs(f"demo-det-{idx}", seg, "synthetic-camera-1", lat, lon, dir_, "medium", 0.81, "Synthetic initial detection awaiting queue intake."))
        repository.update(rec.model_copy(update={"lifecycle_status": HazardLifecycle.detected}))

    for idx, (seg, lat, lon, dir_) in enumerate((
        ("NH-48-Vellore", 12.9125, 78.9472, "eastbound"),
        ("NH-44-Salem", 11.9396, 78.0598, "southbound"),
    ), start=1):
        service.ingest(make_obs(f"demo-ver-{idx}", seg, "synthetic-camera-1", lat, lon, dir_, "high", 0.90, "Synthetic verified hazard ready for signboard publication.", verification_status="verified"))

    for idx, (seg, lat, lon, dir_) in enumerate((
        ("NH-38-Trichy", 10.9334, 78.7385, "northbound"),
        ("NH-544-Coimbatore", 11.0698, 77.0928, "eastbound"),
        ("NH-83-Thanjavur", 10.7429, 78.9479, "westbound"),
    ), start=1):
        v = service.verify(service.ingest(make_obs(f"demo-act-{idx}", seg, "synthetic-camera-1", lat, lon, dir_, "high", 0.92, "Synthetic active highway obstruction.")).hazard_id, TransitionRequest(reason="Synthetic operator verification"), "traffic_authority_operator")
        repository.update(transition(v, HazardLifecycle.active, action="publish_warning", actor_role="system", now=now))

    for idx, (seg, lat, lon, dir_) in enumerate((
        ("NH-38-Madurai", 9.9478, 78.1558, "southbound"),
        ("NH-44-Tirunelveli", 8.4911, 77.6584, "northbound"),
    ), start=1):
        v = service.verify(service.ingest(make_obs(f"demo-inv-{idx}", seg, "synthetic-camera-1", lat, lon, dir_, "medium", 0.86, "Synthetic hazard under field patrol investigation.")).hazard_id, TransitionRequest(reason="Synthetic operator verification"), "traffic_authority_operator")
        a = transition(v, HazardLifecycle.active, action="publish_warning", actor_role="system", now=now)
        repository.update(transition(a, HazardLifecycle.under_investigation, action="dispatch_patrol", actor_role="maintenance_coordinator", now=now))

    for idx, (seg, lat, lon, dir_) in enumerate((
        ("OMR-Adyar", 13.0067, 80.2565, "southbound"),
        ("ECR-Mahabalipuram", 12.6269, 80.1927, "northbound"),
        ("GST-Guduvanchery", 12.8458, 80.0604, "southbound"),
        ("NH-48-Kanchipuram", 12.8364, 79.7053, "westbound"),
    ), start=1):
        hid = service.ingest(make_obs(f"demo-res-{idx}", seg, "synthetic-camera-1", lat, lon, dir_, "medium", 0.88, "Synthetic cleared obstruction.", observed_offset_min=-60)).hazard_id
        service.verify(hid, TransitionRequest(reason="Synthetic verification"), "traffic_authority_operator")
        service.resolve(hid, TransitionRequest(reason="Synthetic clearance verified"), "traffic_authority_operator")

    service.ingest(make_obs("demo-exp-2", "NH-45-Chengalpattu", "synthetic-camera-1", 12.6841, 79.9836, "southbound", "medium", 0.83, "Synthetic expired observation.", observed_offset_min=-120, expires_offset_min=-10, verification_status="verified"))
    service.ingest(make_obs("demo-rej-1", "NH-48-Poonamallee-Shoulder", "synthetic-camera-1", 13.0510, 80.1020, "eastbound", "low", 0.76, "Synthetic false-positive shadow rejected during review.", verification_status="rejected"))
    service.list_hazards()

    # 2. Coverage records across 4 Tamil Nadu corridors
    for source_id, state, health in (
        ("synthetic-camera-1", CoverageState.monitored, SourceHealth.healthy),
        ("synthetic-camera-cgl", CoverageState.monitored, SourceHealth.healthy),
        ("synthetic-camera-kpm", CoverageState.limited, SourceHealth.degraded),
        ("synthetic-camera-tlr", CoverageState.unknown, SourceHealth.unavailable),
    ):
        repository._coverage[source_id] = CoverageRecord(source_id=source_id, state=state, source_health=health, updated_at=now)

    # 3. Maintenance tasks
    t1 = dashboard_store.create_task(
        MaintenanceTaskCreate(
            hazard_id="demo-chn-active-1",
            road_segment_id="NH-48-Guindy",
            category="obstruction_clearance",
            assigned_team="Chennai Highway Patrol",
            priority="high",
            target_response_minutes=30,
        ),
        "traffic_authority_operator",
    )
    t2 = dashboard_store.create_task(
        MaintenanceTaskCreate(
            hazard_id="demo-cgl-pending-1",
            road_segment_id="NH-45-Singaperumal-Koil",
            category="field_inspection",
            assigned_team="Chengalpattu Response Unit",
            priority="medium",
            target_response_minutes=45,
        ),
        "traffic_authority_operator",
    )
    dashboard_store.update_task(
        t2.task_id,
        MaintenanceTaskUpdate(state="under_investigation", progress_note="Synthetic demo: patrol unit en route."),
        "maintenance_coordinator",
    )
    t3 = dashboard_store.create_task(
        MaintenanceTaskCreate(
            hazard_id="demo-tdv-resolved-1",
            road_segment_id="NH-32-Tindivanam",
            category="signage_audit",
            assigned_team="NH-32 Maintenance Crew",
            priority="low",
            target_response_minutes=120,
        ),
        "traffic_authority_operator",
    )
    dashboard_store.update_task(
        t3.task_id,
        MaintenanceTaskUpdate(
            state="awaiting_resolution_verification",
            progress_note="Synthetic demo: tanker cleared and warning cones checked.",
            resolution_evidence_summary="Synthetic patrol confirmation.",
        ),
        "maintenance_coordinator",
    )

    # 4. Audit trail
    dashboard_store.add_audit("hazard_verified", "traffic_authority_operator", "demo-chn-active-1", "Synthetic demo verification", "eligible")
    dashboard_store.add_audit("task_created", "traffic_authority_operator", t1.task_id, "Dispatched Chennai Highway Patrol", "assigned")
    dashboard_store.add_audit("task_updated", "maintenance_coordinator", t2.task_id, "Patrol unit en route", "under_investigation")
    dashboard_store.add_audit("hazard_resolved", "traffic_authority_operator", "demo-tdv-resolved-1", "Lane confirmed clear", "resolved")
    dashboard_store.add_audit("coverage_checked", "system_administrator", "synthetic-camera-tlr", "Marked unknown coverage until camera reconnects", "unknown_coverage")

    # 5. Anonymous speed aggregates
    for _ in range(96):
        dashboard_store.add_speed_aggregate("within_verified_speed_limit")
    for _ in range(31):
        dashboard_store.add_speed_aggregate("above_verified_speed_limit")
    for _ in range(15):
        dashboard_store.add_speed_aggregate("near_threshold_or_uncertain")
