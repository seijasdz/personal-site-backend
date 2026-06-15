from unittest.mock import AsyncMock, Mock

import pytest

from modules.auth.infrastructure.repositories.sqlalchemy_session_repository import (
    SqlAlchemySessionRepository,
)
from modules.auth.infrastructure.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from tests.unit.auth.conftest import SessionFactory, UserFactory


@pytest.mark.asyncio
async def test_user_repository_save_flushes_without_commit() -> None:
    session = AsyncMock()
    session.get = AsyncMock(return_value=None)
    session.add = Mock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    repository = SqlAlchemyUserRepository(session)

    await repository.save(UserFactory.build())

    session.flush.assert_awaited_once()
    session.commit.assert_not_called()


@pytest.mark.asyncio
async def test_session_repository_save_flushes_without_commit() -> None:
    session = AsyncMock()
    session.get = AsyncMock(return_value=None)
    session.add = Mock()
    session.flush = AsyncMock()
    session.commit = AsyncMock()
    repository = SqlAlchemySessionRepository(session)

    await repository.save(SessionFactory.build())

    session.flush.assert_awaited_once()
    session.commit.assert_not_called()
