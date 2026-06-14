from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from tests.unit.auth.conftest import UserFactory

from modules.auth.domain.enums.user_role import UserRole
from modules.auth.infrastructure.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)


@pytest.mark.asyncio
async def test_save_and_get_user_by_id(db_session) -> None:
    user = UserFactory.create(
        id=uuid4(),
        email="persist@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    repository = SqlAlchemyUserRepository(db_session)

    await repository.save(user)
    loaded = await repository.get_by_id(user.id)

    assert loaded is not None
    assert loaded.id == user.id
    assert loaded.email.value == "persist@example.com"
    assert loaded.display_name.value == "Admin User"
    assert loaded.role is UserRole.ADMIN
    assert loaded.is_active is True


@pytest.mark.asyncio
async def test_get_user_by_email(db_session) -> None:
    user = UserFactory.create(
        id=uuid4(),
        email="lookup@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    repository = SqlAlchemyUserRepository(db_session)

    await repository.save(user)
    loaded = await repository.get_by_email(user.email)

    assert loaded is not None
    assert loaded.id == user.id
    assert loaded.email.value == "lookup@example.com"


@pytest.mark.asyncio
async def test_save_updates_existing_user(db_session) -> None:
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    user = UserFactory.create(
        id=uuid4(),
        email="update@example.com",
        role=UserRole.EDITOR,
        created_at=created_at,
    )
    repository = SqlAlchemyUserRepository(db_session)
    await repository.save(user)

    updated_at = created_at + timedelta(hours=1)
    user.assign_role(UserRole.ADMIN, at=updated_at)
    user.deactivate(at=updated_at)
    await repository.save(user)

    loaded = await repository.get_by_id(user.id)

    assert loaded is not None
    assert loaded.role is UserRole.ADMIN
    assert loaded.is_active is False
    assert loaded.updated_at == updated_at


@pytest.mark.asyncio
async def test_get_user_by_id_returns_none_when_missing(db_session) -> None:
    repository = SqlAlchemyUserRepository(db_session)

    loaded = await repository.get_by_id(uuid4())

    assert loaded is None
