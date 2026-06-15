from datetime import UTC, datetime
from uuid import uuid4

from tests.unit.technologies.conftest import TechnologyFactory

from modules.technologies.infrastructure.database.technology_model import (
    TechnologyModel,
)
from modules.technologies.infrastructure.mappers.technology_mapper import (
    TechnologyMapper,
)
from shared.domain.enums.technology_category import TechnologyCategory


def test_technology_mapper_to_domain_maps_all_fields() -> None:
    actor_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    technology = TechnologyFactory.create(
        name="FastAPI",
        slug="fastapi",
        description="Web framework",
        website="https://fastapi.tiangolo.com",
        category=TechnologyCategory.FRAMEWORK,
        created_by=actor_id,
        updated_by=actor_id,
        created_at=created_at,
        updated_at=created_at,
    )
    model = TechnologyMapper.to_model(technology)

    domain = TechnologyMapper.to_domain(model)

    assert domain.id == technology.id
    assert domain.name == "FastAPI"
    assert domain.slug == "fastapi"
    assert domain.description == "Web framework"
    assert domain.website == "https://fastapi.tiangolo.com"
    assert domain.category is TechnologyCategory.FRAMEWORK
    assert domain.icon_media_id is None
    assert domain.created_by == actor_id
    assert domain.updated_by == actor_id
    assert domain.created_at == created_at
    assert domain.updated_at == created_at
    assert domain.deleted_at is None


def test_technology_mapper_update_model_applies_entity_state() -> None:
    actor_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    updated_at = datetime(2026, 2, 1, tzinfo=UTC)
    technology = TechnologyFactory.create(
        name="PostgreSQL",
        slug="postgresql",
        category=TechnologyCategory.DATABASE,
        created_by=actor_id,
        created_at=created_at,
    )
    model = TechnologyModel(
        id=technology.id,
        name="Old Name",
        slug="old-slug",
        description=None,
        website=None,
        category=TechnologyCategory.LANGUAGE,
        icon_media_id=None,
        created_by=actor_id,
        updated_by=actor_id,
        created_at=created_at,
        updated_at=created_at,
        deleted_at=None,
    )
    technology.update(
        name="PostgreSQL",
        slug="postgresql",
        category=TechnologyCategory.DATABASE,
        updated_by=actor_id,
        updated_at=updated_at,
        description="Database",
    )

    TechnologyMapper.update_model(model, technology)

    assert model.name == "PostgreSQL"
    assert model.slug == "postgresql"
    assert model.description == "Database"
    assert model.category is TechnologyCategory.DATABASE
    assert model.updated_at == updated_at
