from datetime import UTC, date, datetime
from uuid import uuid4

from tests.unit.experience.conftest import ExperienceEntryFactory

from modules.experience.domain.value_objects.experience_technology_link import (
    ExperienceTechnologyLink,
)
from modules.experience.infrastructure.database.experience_entry_model import (
    ExperienceEntryModel,
)
from modules.experience.infrastructure.mappers.experience_entry_mapper import (
    ExperienceEntryMapper,
)


def test_experience_mapper_to_domain_maps_all_fields() -> None:
    actor_id = uuid4()
    technology_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    entry = ExperienceEntryFactory.create(
        company="Acme Corp",
        position="Engineer",
        is_current=True,
        created_by=actor_id,
        created_at=created_at,
        technologies=[
            ExperienceTechnologyLink(technology_id=technology_id, display_order=0)
        ],
    )
    model = ExperienceEntryMapper.to_model(entry)
    technology_models = ExperienceEntryMapper.to_technology_models(entry)

    domain = ExperienceEntryMapper.to_domain(
        model,
        technology_models=technology_models,
    )

    assert domain.company == "Acme Corp"
    assert domain.technologies[0].technology_id == technology_id


def test_experience_mapper_update_model_applies_entity_state() -> None:
    actor_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    updated_at = datetime(2026, 2, 1, tzinfo=UTC)
    entry = ExperienceEntryFactory.create(
        company="Acme Corp",
        created_by=actor_id,
        created_at=created_at,
    )
    model = ExperienceEntryModel(
        id=entry.id,
        company="Old Corp",
        company_url=None,
        position="Old Position",
        description="Old description",
        start_date=date(2020, 1, 1),
        end_date=None,
        is_current=True,
        display_order=99,
        logo_media_id=None,
        created_by=actor_id,
        updated_by=actor_id,
        created_at=created_at,
        updated_at=created_at,
    )
    entry.update(
        company="Acme Corp",
        position="Engineer",
        description="Updated",
        start_date=date(2024, 1, 1),
        is_current=False,
        end_date=date(2025, 1, 1),
        display_order=1,
        updated_by=actor_id,
        updated_at=updated_at,
    )

    ExperienceEntryMapper.update_model(model, entry)

    assert model.company == "Acme Corp"
    assert model.is_current is False
    assert model.end_date == date(2025, 1, 1)
