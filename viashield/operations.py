from __future__ import annotations

from datetime import datetime, timezone
from threading import Lock, RLock
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


GateStatus = Literal["not_started", "in_progress", "verified", "failed", "blocked", "requires_independent_approval"]
StopScope = Literal["global", "region", "source"]
RollbackTarget = Literal["configuration", "model"]


class DeploymentGate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    gate_id: str
    title: str
    required_evidence: list[str]
    acceptance_criteria: list[str]
    responsible_reviewer: str
    blocking_conditions: list[str]
    residual_risks: list[str]
    rollback_requirements: list[str]
    status: GateStatus = "not_started"
    approved_by: str | None = None
    approved_at: datetime | None = None


class GateStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    status: GateStatus
    reviewer: str = Field(min_length=1, max_length=128)


class SafetyControlRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    scope: StopScope
    target_id: str | None = Field(default=None, max_length=128)
    reason: str = Field(min_length=1, max_length=300)


class RollbackRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    target: RollbackTarget
    version: str = Field(min_length=1, max_length=128)
    reason: str = Field(min_length=1, max_length=300)


class OperationalStatus(BaseModel):
    shadow_mode: bool
    global_public_advisories_suspended: bool
    suspended_regions: list[str]
    suspended_sources: list[str]
    model_version: str
    configuration_version: str
    last_control_change: datetime | None


DEFAULT_GATES = [
    ("integrated_prototype", "Integrated prototype readiness"),
    ("laboratory_validation", "Laboratory validation"),
    ("data_access", "Data access authorization"),
    ("privacy_impact", "Privacy impact assessment"),
    ("independent_safety_review", "Independent safety review"),
    ("shadow_mode", "Shadow-mode field testing"),
    ("human_factors", "Human-factors evaluation"),
    ("controlled_pilot", "Controlled public-facing pilot authorization"),
    ("pilot_impact", "Pilot impact evaluation"),
    ("production_approval", "Production deployment approval"),
]


class OperationalControl:
    def __init__(self, *, shadow_mode: bool = False) -> None:
        self._lock = RLock()
        self._shadow_mode = shadow_mode
        self._global_stop = False
        self._regions: set[str] = set()
        self._sources: set[str] = set()
        self._model_version = "prototype-unvalidated"
        self._configuration_version = "phase10-default"
        self._last_change: datetime | None = None

    def status(self) -> OperationalStatus:
        with self._lock:
            return OperationalStatus(
                shadow_mode=self._shadow_mode,
                global_public_advisories_suspended=self._global_stop,
                suspended_regions=sorted(self._regions),
                suspended_sources=sorted(self._sources),
                model_version=self._model_version,
                configuration_version=self._configuration_version,
                last_control_change=self._last_change,
            )

    def public_advisories_allowed(self) -> bool:
        with self._lock:
            return not self._shadow_mode and not self._global_stop

    def advisory_allowed(self, source_id: str, segment_id: str) -> bool:
        with self._lock:
            if self._shadow_mode or self._global_stop or source_id in self._sources:
                return False
            # Region identity is not persisted in the in-memory hazard schema.
            # The prototype therefore uses a documented segment-prefix convention.
            return not any(segment_id == region or segment_id.startswith(region + "-") for region in self._regions)

    def suspend(self, request: SafetyControlRequest) -> OperationalStatus:
        with self._lock:
            if request.scope == "global":
                self._global_stop = True
            elif not request.target_id:
                raise ValueError("target_id is required for scoped suspension")
            elif request.scope == "region":
                self._regions.add(request.target_id)
            else:
                self._sources.add(request.target_id)
            self._last_change = datetime.now(timezone.utc)
            return self.status()

    def resume(self, request: SafetyControlRequest) -> OperationalStatus:
        with self._lock:
            if request.scope == "global":
                self._global_stop = False
            elif not request.target_id:
                raise ValueError("target_id is required for scoped resume")
            elif request.scope == "region":
                self._regions.discard(request.target_id)
            else:
                self._sources.discard(request.target_id)
            self._last_change = datetime.now(timezone.utc)
            return self.status()

    def rollback(self, request: RollbackRequest) -> OperationalStatus:
        with self._lock:
            if request.target == "model":
                self._model_version = request.version
            else:
                self._configuration_version = request.version
            self._last_change = datetime.now(timezone.utc)
            return self.status()


class DeploymentGateStore:
    def __init__(self) -> None:
        self._gates = {
            gate_id: DeploymentGate(
                gate_id=gate_id,
                title=title,
                required_evidence=["documented evidence and reproducible test output"],
                acceptance_criteria=["qualified reviewer confirms all criteria"],
                responsible_reviewer="independent authorized reviewer",
                blocking_conditions=["missing evidence", "critical unresolved safety defect"],
                residual_risks=["field validation remains incomplete"],
                rollback_requirements=["suspend public advisories and revert configuration"],
            )
            for gate_id, title in DEFAULT_GATES
        }
        self._lock = Lock()

    def list(self) -> list[DeploymentGate]:
        with self._lock:
            return list(self._gates.values())

    def update(self, gate_id: str, request: GateStatusUpdate) -> DeploymentGate:
        with self._lock:
            if gate_id not in self._gates:
                raise KeyError(gate_id)
            value = self._gates[gate_id].model_copy(update={"status": request.status, "approved_by": request.reviewer, "approved_at": datetime.now(timezone.utc)})
            self._gates[gate_id] = value
            return value

    def all_approved(self) -> bool:
        with self._lock:
            return all(gate.status == "verified" for gate in self._gates.values())
