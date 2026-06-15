from datetime import UTC, date, datetime
from uuid import uuid4

import pytest

from core.uuid7 import uuid7
from modules.experience.domain.entities.experience_entry import ExperienceEntry
from modules.experience.domain.exceptions.experience_errors import (
    DuplicateExperienceTechnologyError,
    InvalidExperienceError,
)
from modules.experience.domain.value_objects.experience_technology_link import (
    ExperienceTechnologyLink,
)


def test_experience_create_sets_audit_fields() -> None:
    actor_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    entry = ExperienceEntry.create(
        id=uuid7(),
        company="Acme Corp",
        position="Engineer",
        description="Description",
        start_date=date(2024, 1, 1),
        is_current=True,
        display_order=0,
        created_by=actor_id,
        created_at=created_at,
    )

    assert entry.created_by == actor_id
    assert entry.updated_by == actor_id
    assert entry.end_date is None


def test_experience_rejects_current_with_end_date() -> None:
    with pytest.raises(InvalidExperienceError, match="end_date"):
        ExperienceEntry.create(
            id=uuid7(),
            company="Acme Corp",
            position="Engineer",
            description="Description",
            start_date=date(2024, 1, 1),
            end_date=date(2025, 1, 1),
            is_current=True,
            display_order=0,
            created_by=uuid4(),
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
        )


def test_experience_rejects_duplicate_technologies() -> None:
    technology_id = uuid4()
    with pytest.raises(DuplicateExperienceTechnologyError):
        ExperienceEntry.create(
            id=uuid7(),
            company="Acme Corp",
            position="Engineer",
            description="Description",
            start_date=date(2024, 1, 1),
            is_current=True,
            display_order=0,
            created_by=uuid4(),
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
            technologies=[
                ExperienceTechnologyLink(
                    technology_id=technology_id,
                    display_order=0,
                ),
                ExperienceTechnologyLink(
                    technology_id=technology_id,
                    display_order=1,
                ),
            ],
        )


def test_experience_update_changes_mutable_fields() -> None:
    entry = ExperienceEntry.create(
        id=uuid7(),
        company="Acme Corp",
        position="Engineer",
        description="Description",
        start_date=date(2024, 1, 1),
        is_current=True,
        display_order=0,
        created_by=uuid4(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    actor_id = entry.created_by
    updated_at = datetime(2026, 2, 1, tzinfo=UTC)

    entry.update(
        company="Beta Corp",
        position="Lead Engineer",
        description="Updated description",
        start_date=date(2023, 6, 1),
        end_date=date(2025, 12, 31),
        is_current=False,
        display_order=2,
        updated_by=actor_id,
        updated_at=updated_at,
    )

    assert entry.company == "Beta Corp"
    assert entry.is_current is False
    assert entry.end_date == date(2025, 12, 31)
