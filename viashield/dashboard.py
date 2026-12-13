from __future__ import annotations

from datetime import datetime, timezone
from threading import Lock
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


TaskState = Literal["unassigned", "assigned", "acknowledged", "under_investigation", "corrective_action_in_progress", "awaiting_resolution_verification", "closed", "cancelled"]


class MaintenanceTaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    hazard_id: str = Field(min_length=1, max_length=128)
    road_segment_id: str = Field(min_length=1, max_length=128)
    category: str = Field(min_length=1, max_length=100)
    assigned_team: str | None = Field(default=None, max_length=128)
    priority: Literal["low", "medium", "high", "critical"] = "medium"
    target_response_minutes: int = Field(default=120, ge=1, le=30 * 24 * 60)


class MaintenanceTaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    state: TaskState
    progress_note: str = Field(min_length=1, max_length=500)
    resolution_evidence_summary: str | None = Field(default=None, max_length=500)


class MaintenanceTask(BaseModel):
    task_id: str
    hazard_id: str
    road_segment_id: str
    category: str
    assigned_team: str | None
    priority: str
    state: TaskState
    assigned_at: datetime
    target_response_minutes: int
    progress_notes: list[str] = Field(default_factory=list)
    resolution_evidence_summary: str | None = None
    completed_at: datetime | None = None
    created_by_role: str


class DashboardSummary(BaseModel):
    generated_at: datetime
    data_freshness: str
    synthetic_data: bool
    counts: dict[str, int]
    coverage: list[dict[str, object]]
    recent_activity: list[dict[str, object]]


class AuditRecord(BaseModel):
    action_id: str
    action_type: str
    actor_role: str
    record_id: str
    occurred_at: datetime
    reason: str
    outcome: str


class SpeedAggregateIngest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str = Field(min_length=1, max_length=128)
    outcome: Literal["within_verified_speed_limit", "above_verified_speed_limit", "near_threshold_or_uncertain"]
    synthetic: bool = True


class SpeedAggregateSummary(BaseModel):
    generated_at: datetime
    total_measurements: int
    within_limit: int
    above_limit: int
    uncertain: int
    synthetic_data: bool
    data_freshness: str


class DashboardStore:
    def __init__(self) -> None:
        self._tasks: dict[str, MaintenanceTask] = {}
        self._audit: list[AuditRecord] = []
        self._counter = 0
        self._speed_counts = {"within_verified_speed_limit": 0, "above_verified_speed_limit": 0, "near_threshold_or_uncertain": 0}
        self._lock = Lock()

    def add_audit(self, action_type: str, actor_role: str, record_id: str, reason: str, outcome: str) -> AuditRecord:
        with self._lock:
            self._counter += 1
            value = AuditRecord(action_id=f"audit-{self._counter}", action_type=action_type, actor_role=actor_role, record_id=record_id, occurred_at=datetime.now(timezone.utc), reason=reason, outcome=outcome)
            self._audit.append(value)
            return value

    def create_task(self, request: MaintenanceTaskCreate, actor_role: str) -> MaintenanceTask:
        with self._lock:
            self._counter += 1
            task = MaintenanceTask(task_id=f"task-{self._counter}", **request.model_dump(), state="assigned" if request.assigned_team else "unassigned", assigned_at=datetime.now(timezone.utc), created_by_role=actor_role)
            self._tasks[task.task_id] = task
            return task

    def update_task(self, task_id: str, request: MaintenanceTaskUpdate, actor_role: str) -> MaintenanceTask:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None:
                raise KeyError(task_id)
            if task.state in {"closed", "cancelled"}:
                raise ValueError("closed or cancelled task cannot be updated")
            completed = datetime.now(timezone.utc) if request.state == "awaiting_resolution_verification" else task.completed_at
            value = task.model_copy(update={"state": request.state, "progress_notes": [*task.progress_notes, request.progress_note], "resolution_evidence_summary": request.resolution_evidence_summary or task.resolution_evidence_summary, "completed_at": completed})
            self._tasks[task_id] = value
            return value

    def tasks(self) -> list[MaintenanceTask]:
        with self._lock:
            return list(self._tasks.values())

    def audit(self) -> list[AuditRecord]:
        with self._lock:
            return list(self._audit)

    def add_speed_aggregate(self, outcome: str) -> None:
        with self._lock:
            self._speed_counts[outcome] = self._speed_counts.get(outcome, 0) + 1

    def speed_summary(self) -> dict[str, int]:
        with self._lock:
            return dict(self._speed_counts)

