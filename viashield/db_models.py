from __future__ import annotations

from datetime import datetime

from geoalchemy2 import Geometry
from sqlalchemy import Boolean, CheckConstraint, DateTime, Float, ForeignKey, Index, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


class RoadSegment(Base):
    __tablename__ = "road_segments"
    __table_args__ = (
        CheckConstraint("verified_speed_limit IS NULL OR verified_speed_limit >= 0", name="ck_road_segment_speed_limit"),
        CheckConstraint("lane_count IS NULL OR lane_count > 0", name="ck_road_segment_lane_count"),
    )
    segment_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    road_name: Mapped[str | None] = mapped_column(String(256))
    road_classification: Mapped[str | None] = mapped_column(String(64))
    geometry: Mapped[object] = mapped_column(Geometry("LINESTRING", srid=4326, spatial_index=True), nullable=False)
    permitted_direction: Mapped[str] = mapped_column(String(32), nullable=False)
    verified_speed_limit: Mapped[int | None] = mapped_column(Integer)
    speed_limit_source: Mapped[str | None] = mapped_column(String(256))
    road_width_m: Mapped[float | None] = mapped_column(Float)
    lane_count: Mapped[int | None] = mapped_column(Integer)
    data_provenance: Mapped[str] = mapped_column(String(256), nullable=False)
    verification_status: Mapped[str] = mapped_column(String(32), nullable=False)
    valid_from: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    valid_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class AuthorizedSource(Base):
    __tablename__ = "authorized_sources"
    source_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    source_type: Mapped[str] = mapped_column(String(64), nullable=False)
    road_segment_id: Mapped[str | None] = mapped_column(ForeignKey("road_segments.segment_id"))
    source_location: Mapped[object | None] = mapped_column(Geometry("POINT", srid=4326))
    coverage_geometry: Mapped[object | None] = mapped_column(Geometry("POLYGON", srid=4326))
    source_health: Mapped[str] = mapped_column(String(32), nullable=False)
    calibration_status: Mapped[str] = mapped_column(String(32), nullable=False)
    authorization_status: Mapped[str] = mapped_column(String(32), nullable=False)
    last_heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class HazardObservation(Base):
    __tablename__ = "hazard_observations"
    __table_args__ = (CheckConstraint("confidence >= 0 AND confidence <= 1", name="ck_observation_confidence"),)
    observation_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    event_id: Mapped[str] = mapped_column(String(128), nullable=False, unique=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("authorized_sources.source_id"), nullable=False)
    hazard_type: Mapped[str] = mapped_column(String(64), nullable=False)
    location: Mapped[object] = mapped_column(Geometry("POINT", srid=4326), nullable=False)
    road_segment_id: Mapped[str | None] = mapped_column(ForeignKey("road_segments.segment_id"))
    affected_direction: Mapped[str] = mapped_column(String(32), nullable=False)
    affected_zone: Mapped[str] = mapped_column(String(128), nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    evidence_summary: Mapped[str] = mapped_column(Text, nullable=False)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    synthetic_data: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    schema_version: Mapped[str] = mapped_column(String(16), nullable=False)


class Hazard(Base):
    __tablename__ = "hazards"
    __table_args__ = (CheckConstraint("expires_at >= first_observed_at", name="ck_hazard_expiry"),)
    hazard_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    observation_id: Mapped[str] = mapped_column(ForeignKey("hazard_observations.observation_id"), nullable=False, unique=True)
    road_segment_id: Mapped[str | None] = mapped_column(ForeignKey("road_segments.segment_id"))
    hazard_type: Mapped[str] = mapped_column(String(64), nullable=False)
    location: Mapped[object] = mapped_column(Geometry("POINT", srid=4326), nullable=False)
    severity: Mapped[str] = mapped_column(String(32), nullable=False)
    lifecycle_status: Mapped[str] = mapped_column(String(32), nullable=False)
    verification_status: Mapped[str] = mapped_column(String(32), nullable=False)
    first_observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    last_confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    resolution_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class SafetyDecision(Base):
    __tablename__ = "safety_decisions"
    decision_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hazard_id: Mapped[str] = mapped_column(ForeignKey("hazards.hazard_id"), nullable=False)
    publication_eligible: Mapped[bool] = mapped_column(Boolean, nullable=False)
    reason_codes: Mapped[str] = mapped_column(Text, nullable=False)
    policy_version: Mapped[str] = mapped_column(String(32), nullable=False)
    evaluated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class RoadCoverage(Base):
    __tablename__ = "road_coverage"
    coverage_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    road_segment_id: Mapped[str] = mapped_column(ForeignKey("road_segments.segment_id"), nullable=False)
    coverage_geometry: Mapped[object] = mapped_column(Geometry("POLYGON", srid=4326), nullable=False)
    coverage_status: Mapped[str] = mapped_column(String(32), nullable=False)
    source_health: Mapped[str] = mapped_column(String(32), nullable=False)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    valid_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class StaticAdvisory(Base):
    __tablename__ = "static_advisories"
    advisory_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    road_segment_id: Mapped[str] = mapped_column(ForeignKey("road_segments.segment_id"), nullable=False)
    advisory_type: Mapped[str] = mapped_column(String(64), nullable=False)
    geometry: Mapped[object] = mapped_column(Geometry("GEOMETRY", srid=4326), nullable=False)
    applicable_direction: Mapped[str] = mapped_column(String(32), nullable=False)
    verified_source: Mapped[str] = mapped_column(String(256), nullable=False)
    verification_status: Mapped[str] = mapped_column(String(32), nullable=False)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    valid_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class HazardLifecycleHistory(Base):
    __tablename__ = "hazard_lifecycle_history"
    history_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    hazard_id: Mapped[str] = mapped_column(ForeignKey("hazards.hazard_id"), nullable=False)
    from_state: Mapped[str | None] = mapped_column(String(32))
    to_state: Mapped[str] = mapped_column(String(32), nullable=False)
    actor_role: Mapped[str] = mapped_column(String(32), nullable=False)
    reason: Mapped[str] = mapped_column(String(300), nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class AuthorityUser(Base):
    __tablename__ = "authority_users"
    user_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    role: Mapped[str] = mapped_column(String(32), nullable=False)
    credential_hash: Mapped[str] = mapped_column(String(256), nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)


class RegionalAdvisory(Base):
    __tablename__ = "regional_advisories"
    advisory_id: Mapped[str] = mapped_column(ForeignKey("hazards.hazard_id"), primary_key=True)
    region_id: Mapped[str] = mapped_column(String(128), nullable=False)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


Index("ix_hazard_observations_location", HazardObservation.location, postgresql_using="gist")
Index("ix_hazards_location", Hazard.location, postgresql_using="gist")
Index("ix_road_coverage_geometry", RoadCoverage.coverage_geometry, postgresql_using="gist")
Index("ix_static_advisories_geometry", StaticAdvisory.geometry, postgresql_using="gist")
