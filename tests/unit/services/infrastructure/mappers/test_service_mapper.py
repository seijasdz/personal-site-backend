from datetime import UTC, datetime
from uuid import uuid4

from tests.unit.services.conftest import ServiceFactory

from modules.services.infrastructure.database.service_model import ServiceModel
from modules.services.infrastructure.mappers.service_mapper import ServiceMapper


def test_service_mapper_to_domain_maps_all_fields() -> None:
    actor_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    service = ServiceFactory.create(
        title="Cloud Architecture",
        slug="cloud",
        summary="Cloud summary",
        description="Cloud description",
        icon_key="cloud",
        display_order=1,
        is_active=True,
        created_by=actor_id,
        updated_by=actor_id,
        created_at=created_at,
        updated_at=created_at,
    )
    model = ServiceMapper.to_model(service)

    domain = ServiceMapper.to_domain(model)

    assert domain.id == service.id
    assert domain.title == "Cloud Architecture"
    assert domain.slug == "cloud"
    assert domain.display_order == 1
    assert domain.is_active is True


def test_service_mapper_update_model_applies_entity_state() -> None:
    actor_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    updated_at = datetime(2026, 2, 1, tzinfo=UTC)
    service = ServiceFactory.create(
        title="Backend",
        slug="backend",
        display_order=0,
        created_by=actor_id,
        created_at=created_at,
    )
    model = ServiceModel(
        id=service.id,
        title="Old Title",
        slug="old-slug",
        summary="Old summary",
        description="Old description",
        icon_key="old",
        display_order=99,
        is_active=False,
        created_by=actor_id,
        updated_by=actor_id,
        created_at=created_at,
        updated_at=created_at,
    )
    service.update(
        title="Backend",
        slug="backend",
        summary="Updated summary",
        description="Updated description",
        icon_key="backend",
        display_order=0,
        is_active=True,
        updated_by=actor_id,
        updated_at=updated_at,
    )

    ServiceMapper.update_model(model, service)

    assert model.title == "Backend"
    assert model.display_order == 0
    assert model.is_active is True
    assert model.updated_at == updated_at
