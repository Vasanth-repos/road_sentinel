from __future__ import annotations

from datetime import datetime
from typing import Protocol

from sqlalchemy import text

from .database import session_scope
from .models import AssuranceDecision, AuditEntry, CoverageRecord, HazardLifecycle, HazardRecord


class HazardRepository(Protocol):
    def ready(self) -> bool: ...
    def source_authorized(self, source_id: str, segment_id: str) -> bool: ...
    def add(self, hazard: HazardRecord) -> HazardRecord: ...
    def get(self, hazard_id: str) -> HazardRecord | None: ...
    def list(self) -> list[HazardRecord]: ...
    def coverage(self) -> list[CoverageRecord]: ...
    def is_duplicate(self, event_id: str) -> bool: ...
    def update(self, hazard: HazardRecord) -> HazardRecord: ...


class InMemoryHazardRepository:
    def __init__(self) -> None:
        self._hazards: dict[str, HazardRecord] = {}
        self._event_ids: set[str] = set()
        self._coverage: dict[str, CoverageRecord] = {}

    def add(self, hazard: HazardRecord) -> HazardRecord:
        if hazard.hazard_id in self._hazards or hazard.event_id in self._event_ids:
            raise ValueError("duplicate event")
        self._hazards[hazard.hazard_id] = hazard
        self._event_ids.add(hazard.event_id)
        self._coverage[hazard.source_id] = CoverageRecord(
            source_id=hazard.source_id,
            state=hazard.coverage_status,
            source_health=hazard.source_health,
            updated_at=hazard.observed_at,
        )
        return hazard

    def ready(self) -> bool:
        return True

    def source_authorized(self, source_id: str, segment_id: str) -> bool:
        return source_id == "synthetic-camera-1"

    def get(self, hazard_id: str) -> HazardRecord | None:
        return self._hazards.get(hazard_id)

    def list(self) -> list[HazardRecord]:
        return list(self._hazards.values())

    def coverage(self) -> list[CoverageRecord]:
        return list(self._coverage.values())

    def is_duplicate(self, event_id: str) -> bool:
        return event_id in self._event_ids

    def update(self, hazard: HazardRecord) -> HazardRecord:
        if hazard.hazard_id not in self._hazards:
            raise KeyError(hazard.hazard_id)
        self._hazards[hazard.hazard_id] = hazard
        return hazard


class SqlAlchemyHazardRepository:
    """PostGIS-backed repository used when ROAD_SENTINEL_STORAGE=postgres (or legacy VIASHIELD_STORAGE=postgres)."""

    def __init__(self, factory) -> None:
        self.factory = factory

    def add(self, hazard: HazardRecord) -> HazardRecord:
        from geoalchemy2.shape import from_shape
        from shapely.geometry import Point
        from .db_models import Hazard, HazardObservation, SafetyDecision
        with session_scope(self.factory) as session:
            if session.query(HazardObservation).filter_by(event_id=hazard.event_id).first() is not None:
                raise ValueError("duplicate event")
            observation = HazardObservation(
                observation_id=hazard.event_id,
                event_id=hazard.event_id,
                source_id=hazard.source_id,
                hazard_type=hazard.hazard_type.value,
                location=from_shape(Point(hazard.longitude, hazard.latitude), srid=4326),
                road_segment_id=hazard.segment_id,
                affected_direction=hazard.direction.value,
                affected_zone=hazard.road_zone,
                confidence=hazard.detection_confidence,
                evidence_summary=hazard.evidence_summary,
                observed_at=hazard.observed_at,
                synthetic_data=True,
                schema_version=hazard.schema_version,
            )
            session.add(observation)
            session.flush()
            session.add(Hazard(
                hazard_id=hazard.hazard_id,
                observation_id=hazard.event_id,
                road_segment_id=hazard.segment_id,
                hazard_type=hazard.hazard_type.value,
                location=from_shape(Point(hazard.longitude, hazard.latitude), srid=4326),
                severity=hazard.severity.value,
                lifecycle_status=hazard.lifecycle_status.value,
                verification_status=hazard.verification_status.value,
                first_observed_at=hazard.observed_at,
                last_confirmed_at=hazard.verification_at,
                expires_at=hazard.expires_at,
            ))
            session.add(SafetyDecision(
                hazard_id=hazard.hazard_id,
                publication_eligible=hazard.assurance.eligible_for_publication,
                reason_codes=",".join(hazard.assurance.reason_codes),
                policy_version="phase2-prototype",
                evaluated_at=hazard.assurance.evaluated_at,
            ))
        return hazard

    def get(self, hazard_id: str) -> HazardRecord | None:
        from .db_models import Hazard, HazardLifecycleHistory, HazardObservation, SafetyDecision
        with session_scope(self.factory) as session:
            row = session.query(Hazard, HazardObservation, SafetyDecision).join(HazardObservation, Hazard.observation_id == HazardObservation.observation_id).outerjoin(SafetyDecision, SafetyDecision.hazard_id == Hazard.hazard_id).filter(Hazard.hazard_id == hazard_id).order_by(SafetyDecision.decision_id.desc()).first()
            if row is None:
                return None
            hazard, observation, decision = row
            from geoalchemy2.shape import to_shape
            from .models import AssuranceDecision, CoverageState, Direction, HazardLifecycle, HazardType, Severity, SourceHealth, VerificationStatus
            location = to_shape(observation.location)
            assurance = AssuranceDecision(
                eligible_for_publication=bool(decision.publication_eligible) if decision else False,
                decision_status="persisted",
                reason_codes=decision.reason_codes.split(",") if decision and decision.reason_codes else [],
                explanation="Persisted Safety Assurance decision.",
                evaluated_at=decision.evaluated_at if decision else hazard.first_observed_at,
            )
            history = session.query(HazardLifecycleHistory).filter_by(hazard_id=hazard.hazard_id).order_by(HazardLifecycleHistory.history_id).all()
            return HazardRecord(
                event_id=observation.event_id, hazard_id=hazard.hazard_id, hazard_type=HazardType(observation.hazard_type), segment_id=observation.road_segment_id or "unknown", source_id=observation.source_id,
                latitude=location.y, longitude=location.x,
                direction=Direction(observation.affected_direction), road_zone=observation.affected_zone, severity=Severity(hazard.severity), detection_confidence=observation.confidence,
                evidence_summary=observation.evidence_summary, observed_at=observation.observed_at, verification_at=hazard.last_confirmed_at, expires_at=hazard.expires_at,
                source_health=SourceHealth.healthy, coverage_status=CoverageState.monitored, verification_status=VerificationStatus(hazard.verification_status), schema_version=observation.schema_version,
                lifecycle_status=HazardLifecycle(hazard.lifecycle_status), assurance=assurance,
                audit_history=[AuditEntry(action=entry.reason, from_state=HazardLifecycle(entry.from_state) if entry.from_state else None, to_state=HazardLifecycle(entry.to_state), actor_role=entry.actor_role, occurred_at=entry.occurred_at) for entry in history],
            )

    def ready(self) -> bool:
        try:
            with session_scope(self.factory) as session:
                session.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    def source_authorized(self, source_id: str, segment_id: str) -> bool:
        from .db_models import AuthorizedSource
        try:
            with session_scope(self.factory) as session:
                row = session.query(AuthorizedSource).filter_by(source_id=source_id, road_segment_id=segment_id, authorization_status="authorized", source_health="healthy").first()
                return row is not None
        except Exception:
            return False

    def list(self) -> list[HazardRecord]:
        from .db_models import Hazard
        with session_scope(self.factory) as session:
            ids = [row.hazard_id for row in session.query(Hazard.hazard_id).all()]
        return [hazard for hazard_id in ids if (hazard := self.get(hazard_id)) is not None]

    def coverage(self) -> list[CoverageRecord]:
        from .db_models import RoadCoverage
        with session_scope(self.factory) as session:
            rows = session.query(RoadCoverage).all()
            return [CoverageRecord(source_id="database", state=row.coverage_status, source_health=row.source_health, updated_at=row.updated_at) for row in rows]

    def is_duplicate(self, event_id: str) -> bool:
        from .db_models import HazardObservation
        with session_scope(self.factory) as session:
            return session.query(HazardObservation.observation_id).filter_by(event_id=event_id).first() is not None

    def update(self, hazard: HazardRecord) -> HazardRecord:
        from .db_models import Hazard, HazardLifecycleHistory, SafetyDecision
        with session_scope(self.factory) as session:
            row = session.get(Hazard, hazard.hazard_id)
            if row is None:
                raise KeyError(hazard.hazard_id)
            row.lifecycle_status = hazard.lifecycle_status.value
            row.verification_status = hazard.verification_status.value
            row.last_confirmed_at = hazard.verification_at
            row.resolution_at = hazard.verification_at if hazard.lifecycle_status.value == "resolved" else row.resolution_at
            decision = session.query(SafetyDecision).filter_by(hazard_id=hazard.hazard_id).order_by(SafetyDecision.decision_id.desc()).first()
            if decision is None:
                session.add(SafetyDecision(hazard_id=hazard.hazard_id, publication_eligible=hazard.assurance.eligible_for_publication, reason_codes=",".join(hazard.assurance.reason_codes), policy_version="phase2-prototype", evaluated_at=hazard.assurance.evaluated_at))
            else:
                decision.publication_eligible = hazard.assurance.eligible_for_publication
                decision.reason_codes = ",".join(hazard.assurance.reason_codes)
                decision.evaluated_at = hazard.assurance.evaluated_at
            existing_history = session.query(HazardLifecycleHistory.history_id).filter_by(hazard_id=hazard.hazard_id).count()
            for entry in hazard.audit_history[existing_history:]:
                session.add(HazardLifecycleHistory(hazard_id=hazard.hazard_id, from_state=entry.from_state.value if entry.from_state else None, to_state=entry.to_state.value, actor_role=entry.actor_role, reason=entry.action, occurred_at=entry.occurred_at))
        return hazard

    def road_segments(self) -> list[dict[str, str | None]]:
        from .db_models import RoadSegment
        with session_scope(self.factory) as session:
            return [{"segment_id": row.segment_id, "road_name": row.road_name, "permitted_direction": row.permitted_direction, "verification_status": row.verification_status} for row in session.query(RoadSegment).all()]

    def road_segment(self, segment_id: str) -> dict[str, str | None] | None:
        from .db_models import RoadSegment
        with session_scope(self.factory) as session:
            row = session.get(RoadSegment, segment_id)
            return None if row is None else {"segment_id": row.segment_id, "road_name": row.road_name, "permitted_direction": row.permitted_direction, "verification_status": row.verification_status}

    def regional_advisories(self, region_id: str) -> list[dict[str, object]]:
        from .db_models import RegionalAdvisory
        with session_scope(self.factory) as session:
            return [{"advisory_id": row.advisory_id, "region_id": row.region_id, "hazard_id": row.advisory_id, "generated_at": row.generated_at} for row in session.query(RegionalAdvisory).filter_by(region_id=region_id).all()]

    def regions(self) -> list[dict[str, str]]:
        from .db_models import RegionalAdvisory
        with session_scope(self.factory) as session:
            return [{"region_id": region_id} for (region_id,) in session.query(RegionalAdvisory.region_id).distinct().all()]

    def coverage_for_region(self, region_id: str) -> list[CoverageRecord]:
        from .db_models import RoadCoverage
        with session_scope(self.factory) as session:
            rows = session.query(RoadCoverage).filter(RoadCoverage.road_segment_id.like(f"{region_id}%")).all()
            return [CoverageRecord(source_id="database", state=row.coverage_status, source_health=row.source_health, updated_at=row.updated_at) for row in rows]

    def static_advisories(self) -> list[dict[str, str]]:
        from .db_models import StaticAdvisory
        with session_scope(self.factory) as session:
            return [{"advisory_id": row.advisory_id, "road_segment_id": row.road_segment_id, "advisory_type": row.advisory_type, "applicable_direction": row.applicable_direction, "verification_status": row.verification_status} for row in session.query(StaticAdvisory).all()]
