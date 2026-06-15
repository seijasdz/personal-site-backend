from datetime import UTC, datetime
from uuid import uuid4

import pytest
from tests.unit.auth.conftest import UserFactory

from core.uuid7 import uuid7
from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.auth.infrastructure.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)


@pytest.mark.asyncio
async def test_unit_of_work_commit_persists_repository_changes(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user = UserFactory.create(
        id=uuid7(),
        email="uow-commit@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with create_unit_of_work(session_factory) as unit_of_work:
        repository = SqlAlchemyUserRepository(unit_of_work.session)
        await repository.save(user)
        await unit_of_work.commit()

    async with session_factory() as verify_session:
        repository = SqlAlchemyUserRepository(verify_session)
        loaded = await repository.get_by_id(user.id)

    assert loaded is not None
    assert loaded.email.value == "uow-commit@example.com"


@pytest.mark.asyncio
async def test_unit_of_work_rollback_discards_repository_changes(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user = UserFactory.create(
        id=uuid7(),
        email="uow-rollback@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with create_unit_of_work(session_factory) as unit_of_work:
        repository = SqlAlchemyUserRepository(unit_of_work.session)
        await repository.save(user)
        await unit_of_work.rollback()

    async with session_factory() as verify_session:
        repository = SqlAlchemyUserRepository(verify_session)
        loaded = await repository.get_by_id(user.id)

    assert loaded is None


@pytest.mark.asyncio
async def test_unit_of_work_exit_without_commit_discards_changes(db_engine) -> None:
    session_factory = create_session_factory(db_engine)
    user = UserFactory.create(
        id=uuid4(),
        email="uow-no-commit@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    async with create_unit_of_work(session_factory) as unit_of_work:
        repository = SqlAlchemyUserRepository(unit_of_work.session)
        await repository.save(user)

    async with session_factory() as verify_session:
        repository = SqlAlchemyUserRepository(verify_session)
        loaded = await repository.get_by_id(user.id)

    assert loaded is None
