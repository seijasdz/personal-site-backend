from datetime import UTC, datetime
from uuid import uuid4

import pytest

from core.uuid7 import uuid7
from modules.services.domain.entities.service import Service
from modules.services.domain.exceptions.service_errors import InvalidServiceError


def test_service_create_sets_audit_fields() -> None:
    actor_id = uuid4()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    service = Service.create(
        id=uuid7(),
        title="Cloud Architecture",
        slug="cloud",
        summary="Cloud summary",
        description="Cloud description",
        icon_key="cloud",
        display_order=1,
        is_active=True,
        created_by=actor_id,
        created_at=created_at,
    )

    assert service.created_by == actor_id
    assert service.updated_by == actor_id
    assert service.created_at == created_at
    assert service.updated_at == created_at


def test_service_rejects_empty_title() -> None:
    with pytest.raises(InvalidServiceError, match="title"):
        Service.create(
            id=uuid7(),
            title="   ",
            slug="backend",
            summary="Summary",
            description="Description",
            icon_key="backend",
            display_order=0,
            is_active=True,
            created_by=uuid4(),
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
        )


def test_service_rejects_negative_display_order() -> None:
    with pytest.raises(InvalidServiceError, match="display_order"):
        Service.create(
            id=uuid7(),
            title="Backend",
            slug="backend",
            summary="Summary",
            description="Description",
            icon_key="backend",
            display_order=-1,
            is_active=True,
            created_by=uuid4(),
            created_at=datetime(2026, 1, 1, tzinfo=UTC),
        )


def test_service_update_changes_mutable_fields() -> None:
    service = Service.create(
        id=uuid7(),
        title="Backend",
        slug="backend",
        summary="Summary",
        description="Description",
        icon_key="backend",
        display_order=0,
        is_active=True,
        created_by=uuid4(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    actor_id = service.created_by
    updated_at = datetime(2026, 2, 1, tzinfo=UTC)

    service.update(
        title="Cloud",
        slug="cloud",
        summary="Updated summary",
        description="Updated description",
        icon_key="cloud",
        display_order=2,
        is_active=False,
        updated_by=actor_id,
        updated_at=updated_at,
    )

    assert service.title == "Cloud"
    assert service.slug == "cloud"
    assert service.display_order == 2
    assert service.is_active is False
    assert service.updated_at == updated_at


def test_service_generates_slug_from_title_when_not_provided() -> None:
    from modules.services.application.slug_resolution import resolve_service_slug

    slug = resolve_service_slug(title="Cloud Architecture", slug=None)

    assert slug.value == "cloud-architecture"
