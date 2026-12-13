from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


EngagementStatus = Literal[
    "identified", "research_pending", "contact_verified", "outreach_draft_prepared", "awaiting_user_approval",
    "contacted", "response_received", "meeting_scheduled", "under_discussion", "proposal_submitted",
    "approval_pending", "approved", "rejected", "on_hold",
]
Priority = Literal["immediate", "near_term", "long_term", "further_research", "not_suitable"]
PermissionStatus = Literal["not_requested", "drafted", "requested_pending", "granted", "rejected"]


class Stakeholder(BaseModel):
    model_config = ConfigDict(extra="forbid")
    stakeholder_id: str = Field(min_length=1, max_length=80)
    organization_name: str = Field(min_length=1, max_length=200)
    category: str = Field(min_length=1, max_length=100)
    official_website: str = Field(min_length=8, max_length=300)
    geographic_jurisdiction: str = Field(min_length=1, max_length=200)
    relevant_department: str = Field(min_length=1, max_length=200)
    collaboration_opportunity: str = Field(min_length=1, max_length=1000)
    required_permissions: list[str] = Field(default_factory=list)
    official_contact_channel: str = Field(min_length=1, max_length=300)
    source_url: str = Field(min_length=8, max_length=300)
    information_verified_on: date
    collaboration_priority: Priority
    engagement_status: EngagementStatus = "identified"
    outstanding_questions: list[str] = Field(default_factory=list)
    next_action: str | None = Field(default=None, max_length=500)
    follow_up_date: date | None = None
    permission_status: PermissionStatus = "not_requested"


class StakeholderRegistry:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self._records: dict[str, Stakeholder] = {}
        if self.path.exists():
            values = json.loads(self.path.read_text(encoding="utf-8"))
            self._records = {item["stakeholder_id"]: Stakeholder.model_validate(item) for item in values}

    def add(self, stakeholder: Stakeholder) -> Stakeholder:
        if stakeholder.stakeholder_id in self._records:
            raise ValueError("duplicate stakeholder_id")
        self._records[stakeholder.stakeholder_id] = stakeholder
        return stakeholder

    def get(self, stakeholder_id: str) -> Stakeholder | None:
        return self._records.get(stakeholder_id)

    def list(self) -> list[Stakeholder]:
        return list(self._records.values())

    def update(self, stakeholder_id: str, **changes: object) -> Stakeholder:
        current = self._records.get(stakeholder_id)
        if current is None:
            raise KeyError(stakeholder_id)
        value = current.model_copy(update=changes)
        if value.engagement_status in {"contacted", "response_received", "meeting_scheduled", "under_discussion", "proposal_submitted", "approval_pending", "approved"} and value.official_contact_channel.startswith("placeholder:"):
            raise ValueError("contacted status requires a verified institutional channel")
        self._records[stakeholder_id] = value
        return value

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps([record.model_dump(mode="json") for record in self.list()], indent=2), encoding="utf-8")

    def export(self) -> list[dict[str, object]]:
        return [record.model_dump(mode="json") for record in self.list()]
