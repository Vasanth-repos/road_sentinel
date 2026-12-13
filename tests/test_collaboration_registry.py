from datetime import date

import pytest

from collaboration.registry import Stakeholder, StakeholderRegistry


def record() -> Stakeholder:
    return Stakeholder(
        stakeholder_id="academic-coers",
        organization_name="IIT Madras Centre of Excellence for Road Safety",
        category="academic",
        official_website="https://coers.iitm.ac.in/",
        geographic_jurisdiction="India / Chennai",
        relevant_department="Centre of Excellence for Road Safety",
        collaboration_opportunity="Independent evaluation and human-factors guidance",
        required_permissions=["research collaboration approval"],
        official_contact_channel="official website contact route",
        source_url="https://coers.iitm.ac.in/about-coers/",
        information_verified_on=date(2026, 12, 13),
        collaboration_priority="immediate",
        outstanding_questions=["Would an academic review be in scope?"],
    )


def test_registry_add_duplicate_status_permission_and_persistence(tmp_path) -> None:
    registry = StakeholderRegistry(tmp_path / "stakeholders.json")
    registry.add(record())
    with pytest.raises(ValueError):
        registry.add(record())
    updated = registry.update("academic-coers", engagement_status="outreach_draft_prepared", permission_status="drafted", follow_up_date=date(2027, 1, 10))
    assert updated.permission_status == "drafted"
    registry.save()
    restored = StakeholderRegistry(tmp_path / "stakeholders.json")
    assert restored.get("academic-coers").follow_up_date == date(2027, 1, 10)
    assert restored.export()[0]["organization_name"].startswith("IIT Madras")


def test_contacted_requires_institutional_channel(tmp_path) -> None:
    registry = StakeholderRegistry(tmp_path / "stakeholders.json")
    registry.add(record().model_copy(update={"official_contact_channel": "placeholder: confirm official route"}))
    with pytest.raises(ValueError):
        registry.update("academic-coers", engagement_status="contacted")
