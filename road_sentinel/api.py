from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from signboard.corridor import CorridorInput, CorridorResult, simulate
from pydantic import BaseModel, ConfigDict, Field

from .assurance import SafetyAssuranceEngine
from .config import Settings
from .dashboard import DashboardStore, DashboardSummary, AuditRecord, MaintenanceTask, MaintenanceTaskCreate, MaintenanceTaskUpdate, SpeedAggregateIngest, SpeedAggregateSummary
from .database import create_session_factory
from .logging_config import configure_logging
from .models import CoverageRecord, HazardLifecycle, HazardRecord, Observation, RegionalAdvisoryResponse, RoadSegmentResponse, StaticAdvisoryResponse, SystemStatus, TransitionRequest
from .operations import DeploymentGateStore, GateStatusUpdate, OperationalControl, OperationalStatus, RollbackRequest, SafetyControlRequest, DeploymentGate
from .repository import InMemoryHazardRepository, SqlAlchemyHazardRepository
from .security import require_admin, require_source
from .request_limits import RequestSizeLimit
from .service import HazardService

logger = logging.getLogger("road_sentinel.api")


class LegacyEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_id: str = Field(min_length=1, max_length=128)
    source_id: str = Field(min_length=1, max_length=128)
    segment_id: str = Field(min_length=1, max_length=128)
    direction: Literal["northbound", "southbound", "eastbound", "westbound", "unknown"]
    observed_at: datetime
    expires_at: datetime
    evidence_status: Literal["pending", "verified", "rejected"]
    coverage_status: Literal["known", "unknown"]
    hazard_type: Literal["stationary_vehicle_obstruction"]


class LegacyRecord(LegacyEvent):
    state: Literal["pending_review", "published", "expired", "resolved"]


class Clock:
    def now(self) -> datetime:
        return datetime.now(timezone.utc)


def create_app(*, clock: Clock | None = None, repository=None, settings: Settings | None = None, seed_demo: bool = False) -> FastAPI:
    configure_logging()
    app = FastAPI(title="Road Sentinel Backend", version="0.2.0", description="Privacy-first synthetic hazard backend")
    app_settings = settings or Settings.from_env()
    app_clock = clock or Clock()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(app_settings.cors_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH", "OPTIONS"],
        allow_headers=["Content-Type", "X-Admin-Token", "X-Role", "X-Source-Token"],
    )
    if repository is not None:
        app_repository = repository
    elif app_settings.storage_mode == "postgres":
        app_repository = SqlAlchemyHazardRepository(create_session_factory())
    else:
        app_repository = InMemoryHazardRepository()
    allowed_sources = {"synthetic-camera-1"}
    assurance = SafetyAssuranceEngine(app_settings, app_repository, allowed_sources)
    service = HazardService(app_repository, assurance, app_clock)
    legacy_events: dict[str, LegacyRecord] = {}
    dashboard_store = DashboardStore()
    operational_control = OperationalControl(shadow_mode=app_settings.shadow_mode)
    deployment_gates = DeploymentGateStore()

    def source_dependency(request: Request, x_source_token: str | None = Header(default=None)) -> str:
        if Settings._is_placeholder(app_settings.source_token) and not is_local_peer(request):
            raise HTTPException(401, "authorized source required")
        return require_source(app_settings, x_source_token)

    def is_local_peer(request: Request) -> bool:
        return request.client is not None and request.client.host in {"127.0.0.1", "::1", "testclient"}

    def admin_dependency(request: Request, x_admin_token: str | None = Header(default=None), x_role: str | None = Header(default=None)) -> str:
        if Settings._is_placeholder(app_settings.admin_token) and not is_local_peer(request):
            raise HTTPException(403, "authorized role required")
        return require_admin(app_settings, x_admin_token, x_role)

    def dashboard_dependency(role: str = Depends(admin_dependency)) -> str:
        return role

    if app_settings.storage_mode == "memory":
        from .video_demo import register_video_demo
        register_video_demo(app, admin_dependency, app_settings, app_clock, operational_control)

        from time import monotonic

        preview = None

        @app.post("/api/v1/dashboard/corridor-demo", response_model=CorridorResult)
        async def corridor_demo(case: CorridorInput, request: Request, role: str = Depends(dashboard_dependency)):
            nonlocal preview
            if (role not in {"system_administrator", "traffic_authority_operator", "safety_analyst"}
                    or not request.client or request.client.host not in {"127.0.0.1", "::1", "testclient"}):
                raise HTTPException(403, "Local simulator access required")
            preview = None
            started = monotonic()
            result = simulate(case, app_clock.now())
            if (result.synthetic and result.board.synthetic and result.board.mode == "warning"
                    and case.direction == "eastbound" and case.network == "online"):
                preview = (result.evaluated_at, result.board.valid_until, started)
            return result

        @app.get("/api/v1/corridor-demo/preview")
        async def corridor_preview(request: Request):
            nonlocal preview
            if not request.client or request.client.host not in {"127.0.0.1", "::1", "testclient"}:
                raise HTTPException(403, "Local simulator access required")
            remaining = 0
            if preview:
                issued, expires, started = preview
                now = app_clock.now()
                lifetime = (expires - issued).total_seconds()
                if issued <= now < expires and 0 < lifetime <= 8:
                    remaining = max(0, int(1000 * min((expires - now).total_seconds(),
                                                      lifetime - (monotonic() - started))))
                if not remaining:
                    preview = None
            return JSONResponse({"synthetic": True, "corridor": "village-east-v1",
                                 "direction": "eastbound", "warning_ms": remaining},
                                headers={"Cache-Control": "no-store"})

    app.add_middleware(RequestSizeLimit, limit=app_settings.max_request_bytes)

    @app.middleware("http")
    async def response_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
        return response

    @app.exception_handler(ValueError)
    async def value_error_handler(_: Request, exc: ValueError):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/ready")
    def ready() -> dict[str, str]:
        if not app_repository.ready():
            raise HTTPException(status_code=503, detail="configured storage unavailable")
        return {"status": "ready", "storage": app_settings.storage_mode}

    @app.post("/events", response_model=LegacyRecord, status_code=status.HTTP_201_CREATED)
    def legacy_ingest(event: LegacyEvent, _: str = Depends(source_dependency)) -> LegacyRecord:
        now = app_clock.now().astimezone(timezone.utc)
        observed_at = event.observed_at.astimezone(timezone.utc) if event.observed_at.tzinfo else event.observed_at
        expires_at = event.expires_at.astimezone(timezone.utc) if event.expires_at.tzinfo else event.expires_at
        if expires_at <= observed_at or expires_at <= now or observed_at > now + timedelta(minutes=5) or observed_at < now - timedelta(hours=24):
            raise HTTPException(status_code=422, detail="stale or invalid event window")
        if event.evidence_status == "rejected":
            raise HTTPException(status_code=422, detail="rejected evidence cannot be ingested")
        if event.event_id in legacy_events:
            raise HTTPException(status_code=409, detail="duplicate event_id")
        values = event.model_dump()
        values.update(observed_at=observed_at, expires_at=expires_at, state="published" if event.evidence_status == "verified" and event.coverage_status == "known" else "pending_review")
        record = LegacyRecord(**values)
        legacy_events[event.event_id] = record
        return record

    @app.get("/advisories", response_model=list[LegacyRecord])
    def legacy_advisories() -> list[LegacyRecord]:
        now = app_clock.now().astimezone(timezone.utc)
        return [event for event in legacy_events.values() if event.state == "published" and event.expires_at > now]

    @app.post("/api/v1/observations", response_model=HazardRecord, status_code=status.HTTP_201_CREATED)
    def ingest(observation: Observation, _: str = Depends(source_dependency)):
        if observation.source_id not in allowed_sources:
            raise HTTPException(status_code=403, detail="source is not authorized")
        if not app_repository.source_authorized(observation.source_id, observation.segment_id):
            raise HTTPException(status_code=403, detail="source is not authorized for road segment")
        try:
            return service.ingest(observation)
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @app.get("/api/v1/hazards", response_model=list[HazardRecord])
    def hazards() -> list[HazardRecord]:
        return [hazard for hazard in service.list_hazards() if hazard is not None]

    @app.get("/api/v1/hazards/{hazard_id}", response_model=HazardRecord)
    def hazard(hazard_id: str) -> HazardRecord:
        value = service.get(hazard_id)
        if value is None:
            raise HTTPException(status_code=404, detail="hazard not found")
        return value

    @app.get("/api/v1/advisories", response_model=list[HazardRecord])
    def advisories() -> list[HazardRecord]:
        return [hazard for hazard in service.advisories() if operational_control.advisory_allowed(hazard.source_id, hazard.segment_id)]

    @app.get("/api/v1/coverage", response_model=list[CoverageRecord])
    def coverage() -> list[CoverageRecord]:
        return app_repository.coverage()

    def require_database_reader():
        if not hasattr(app_repository, "road_segments"):
            raise HTTPException(status_code=503, detail="geospatial database unavailable")
        return app_repository

    @app.get("/api/v1/road-segments", response_model=list[RoadSegmentResponse])
    def road_segments():
        return require_database_reader().road_segments()

    @app.get("/api/v1/road-segments/{segment_id}", response_model=RoadSegmentResponse)
    def road_segment(segment_id: str):
        value = require_database_reader().road_segment(segment_id)
        if value is None:
            raise HTTPException(status_code=404, detail="road segment not found")
        return value

    @app.get("/api/v1/regions")
    def regions():
        return require_database_reader().regions()

    @app.get("/api/v1/regions/{region_id}/advisories", response_model=list[RegionalAdvisoryResponse])
    def regional_advisories(region_id: str):
        return require_database_reader().regional_advisories(region_id)

    @app.get("/api/v1/regions/{region_id}/coverage", response_model=list[CoverageRecord])
    def regional_coverage(region_id: str):
        return require_database_reader().coverage_for_region(region_id)

    @app.get("/api/v1/static-advisories", response_model=list[StaticAdvisoryResponse])
    def static_advisories():
        return require_database_reader().static_advisories()

    @app.post("/api/v1/hazards/{hazard_id}/verify", response_model=HazardRecord)
    def verify(hazard_id: str, request: TransitionRequest, role: str = Depends(admin_dependency)):
        try:
            return service.verify(hazard_id, request, role)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="hazard not found") from exc
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @app.post("/api/v1/hazards/{hazard_id}/resolve", response_model=HazardRecord)
    def resolve(hazard_id: str, request: TransitionRequest, role: str = Depends(admin_dependency)):
        try:
            return service.resolve(hazard_id, request, role)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="hazard not found") from exc
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    @app.get("/api/v1/system/status", response_model=SystemStatus)
    def system_status() -> SystemStatus:
        return SystemStatus(service="road_sentinel", status="operational", storage=app_settings.storage_mode, privacy_mode="road_level_only", synthetic_data_only=True)

    @app.get("/api/v1/operations/status", response_model=OperationalStatus)
    def operations_status(role: str = Depends(dashboard_dependency)) -> OperationalStatus:
        return operational_control.status()

    @app.post("/api/v1/operations/emergency-stop", response_model=OperationalStatus)
    def emergency_stop(request: SafetyControlRequest, role: str = Depends(admin_dependency)) -> OperationalStatus:
        if role not in {"system_administrator", "traffic_authority_operator"}:
            raise HTTPException(status_code=403, detail="role cannot suspend operations")
        try:
            return operational_control.suspend(request)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.post("/api/v1/operations/resume", response_model=OperationalStatus)
    def resume_operations(request: SafetyControlRequest, role: str = Depends(admin_dependency)) -> OperationalStatus:
        if role != "system_administrator":
            raise HTTPException(status_code=403, detail="only system administrator can resume operations")
        try:
            return operational_control.resume(request)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @app.post("/api/v1/operations/rollback", response_model=OperationalStatus)
    def rollback(request: RollbackRequest, role: str = Depends(admin_dependency)) -> OperationalStatus:
        if role != "system_administrator":
            raise HTTPException(status_code=403, detail="only system administrator can rollback")
        return operational_control.rollback(request)

    @app.get("/api/v1/deployment/gates", response_model=list[DeploymentGate])
    def deployment_gates_list(role: str = Depends(dashboard_dependency)) -> list[DeploymentGate]:
        return deployment_gates.list()

    @app.post("/api/v1/deployment/gates/{gate_id}", response_model=DeploymentGate)
    def deployment_gate_update(gate_id: str, request: GateStatusUpdate, role: str = Depends(admin_dependency)) -> DeploymentGate:
        if role not in {"system_administrator", "safety_analyst"}:
            raise HTTPException(status_code=403, detail="role cannot update deployment gates")
        try:
            return deployment_gates.update(gate_id, request)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="deployment gate not found") from exc

    @app.post("/api/v1/deployment/approve")
    def deployment_approve(role: str = Depends(admin_dependency)) -> dict[str, object]:
        if role != "system_administrator":
            raise HTTPException(status_code=403, detail="only system administrator can approve deployment")
        if not deployment_gates.all_approved():
            raise HTTPException(status_code=409, detail="all mandatory deployment gates must be verified")
        return {"approved": True, "note": "independent safety approval is still required"}

    @app.get("/api/v1/dashboard/summary", response_model=DashboardSummary)
    def dashboard_summary(role: str = Depends(dashboard_dependency)) -> DashboardSummary:
        hazards = service.list_hazards()
        counts = {state.value: sum(1 for hazard in hazards if hazard and hazard.lifecycle_status == state) for state in HazardLifecycle}
        return DashboardSummary(generated_at=app_clock.now(), data_freshness="synthetic in-memory data", synthetic_data=True, counts=counts, coverage=[record.model_dump() for record in app_repository.coverage()], recent_activity=[record.model_dump() for record in dashboard_store.audit()[-10:]])

    @app.get("/api/v1/dashboard/verification-queue", response_model=list[HazardRecord])
    def verification_queue(role: str = Depends(dashboard_dependency)) -> list[HazardRecord]:
        return [hazard for hazard in service.list_hazards() if hazard and hazard.lifecycle_status.value in {"detected", "pending_verification"}]

    @app.get("/api/v1/dashboard/tasks", response_model=list[MaintenanceTask])
    def dashboard_tasks(role: str = Depends(dashboard_dependency)) -> list[MaintenanceTask]:
        return dashboard_store.tasks()

    @app.post("/api/v1/dashboard/tasks", response_model=MaintenanceTask, status_code=status.HTTP_201_CREATED)
    def create_dashboard_task(request: MaintenanceTaskCreate, role: str = Depends(dashboard_dependency)) -> MaintenanceTask:
        if role not in {"traffic_authority_operator", "maintenance_coordinator", "system_administrator", "verifier", "investigator"}:
            raise HTTPException(status_code=403, detail="role cannot create maintenance tasks")
        linked_hazard = hazard(request.hazard_id)
        if linked_hazard.segment_id != request.road_segment_id:
            raise HTTPException(status_code=422, detail="road segment does not match the hazard")
        task = dashboard_store.create_task(request, role)
        dashboard_store.add_audit("task_created", role, task.task_id, "authorized dashboard action", "created")
        return task

    @app.patch("/api/v1/dashboard/tasks/{task_id}", response_model=MaintenanceTask)
    def update_dashboard_task(task_id: str, request: MaintenanceTaskUpdate, role: str = Depends(dashboard_dependency)) -> MaintenanceTask:
        if role not in {"maintenance_coordinator", "system_administrator", "verifier", "investigator"}:
            raise HTTPException(status_code=403, detail="role cannot update maintenance tasks")
        try:
            task = dashboard_store.update_task(task_id, request, role)
        except KeyError as exc:
            raise HTTPException(status_code=404, detail="task not found") from exc
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        dashboard_store.add_audit("task_updated", role, task.task_id, request.progress_note, "updated")
        return task

    @app.get("/api/v1/dashboard/audit", response_model=list[AuditRecord])
    def dashboard_audit(role: str = Depends(dashboard_dependency)) -> list[AuditRecord]:
        if role not in {"auditor", "system_administrator", "safety_analyst"}:
            raise HTTPException(status_code=403, detail="role cannot view audit records")
        return dashboard_store.audit()

    @app.post("/api/v1/signboard/aggregates", status_code=status.HTTP_202_ACCEPTED)
    def ingest_speed_aggregate(value: SpeedAggregateIngest, _: str = Depends(source_dependency)) -> dict[str, str]:
        if value.source_id != "synthetic-signboard-sensor":
            raise HTTPException(status_code=403, detail="signboard source is not authorized")
        dashboard_store.add_speed_aggregate(value.outcome)
        return {"status": "accepted", "storage": "aggregate_only"}

    @app.get("/api/v1/dashboard/speed-analytics", response_model=SpeedAggregateSummary)
    def speed_analytics(role: str = Depends(dashboard_dependency)) -> SpeedAggregateSummary:
        counts = dashboard_store.speed_summary()
        return SpeedAggregateSummary(generated_at=app_clock.now(), total_measurements=sum(counts.values()), within_limit=counts.get("within_verified_speed_limit", 0), above_limit=counts.get("above_verified_speed_limit", 0), uncertain=counts.get("near_threshold_or_uncertain", 0), synthetic_data=True, data_freshness="synthetic aggregate in-memory data")

    if seed_demo and app_settings.storage_mode == "memory":
        from .synthetic import seed_demo_state
        seed_demo_state(repository=app_repository, service=service, dashboard_store=dashboard_store, now=app_clock.now())

    return app


app = create_app(seed_demo=True)
