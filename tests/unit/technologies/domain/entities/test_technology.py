from datetime import UTC, datetime

import pytest
from tests.unit.technologies.conftest import TechnologyFactory

from modules.technologies.domain.exceptions.technology_errors import (
    InvalidTechnologyError,
    TechnologyAlreadyDeletedError,
)
from shared.domain.enums.technology_category import TechnologyCategory


def test_technology_create_sets_audit_fields() -> None:
    technology = TechnologyFactory.create(
        name="FastAPI",
        slug="fastapi",
        category=TechnologyCategory.FRAMEWORK,
    )

    assert technology.name == "FastAPI"
    assert technology.slug == "fastapi"
    assert technology.category == TechnologyCategory.FRAMEWORK
    assert technology.is_deleted is False


def test_technology_rejects_empty_name() -> None:
    with pytest.raises(InvalidTechnologyError, match="name must not be empty"):
        TechnologyFactory.create(name="   ", slug="python")


def test_technology_update_changes_mutable_fields() -> None:
    technology = TechnologyFactory.create()
    actor_id = technology.created_by
    updated_at = datetime(2026, 2, 1, tzinfo=UTC)

    technology.update(
        name="PostgreSQL",
        slug="postgresql",
        category=TechnologyCategory.DATABASE,
        updated_by=actor_id,
        updated_at=updated_at,
        description="Database",
        website="https://postgresql.org",
    )

    assert technology.name == "PostgreSQL"
    assert technology.slug == "postgresql"
    assert technology.category == TechnologyCategory.DATABASE
    assert technology.updated_at == updated_at


def test_technology_soft_delete_marks_deleted_state() -> None:
    technology = TechnologyFactory.create()
    deleted_at = datetime(2026, 2, 1, tzinfo=UTC)

    technology.soft_delete(at=deleted_at, deleted_by=technology.created_by)

    assert technology.is_deleted is True
    assert technology.deleted_at == deleted_at


def test_technology_soft_delete_is_idempotent_guarded() -> None:
    technology = TechnologyFactory.create()
    deleted_at = datetime(2026, 2, 1, tzinfo=UTC)
    technology.soft_delete(at=deleted_at, deleted_by=technology.created_by)

    with pytest.raises(TechnologyAlreadyDeletedError):
        technology.soft_delete(at=deleted_at, deleted_by=technology.created_by)


def test_technology_update_rejects_deleted_entity() -> None:
    technology = TechnologyFactory.create()
    deleted_at = datetime(2026, 2, 1, tzinfo=UTC)
    technology.soft_delete(at=deleted_at, deleted_by=technology.created_by)

    with pytest.raises(TechnologyAlreadyDeletedError, match="cannot be updated"):
        technology.update(
            name="Python",
            slug="python",
            category=TechnologyCategory.LANGUAGE,
            updated_by=technology.created_by,
            updated_at=deleted_at,
        )
