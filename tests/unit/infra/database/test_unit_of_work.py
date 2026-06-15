from unittest.mock import AsyncMock, Mock

import pytest

from core.database.exceptions import UnitOfWorkError
from infra.database.unit_of_work import SqlAlchemyUnitOfWork


@pytest.mark.asyncio
async def test_unit_of_work_commit_marks_transaction_committed() -> None:
    session = AsyncMock()
    session.__aenter__ = AsyncMock(return_value=session)
    session.__aexit__ = AsyncMock(return_value=None)
    session_factory = Mock(return_value=session)
    unit_of_work = SqlAlchemyUnitOfWork(session_factory=session_factory)

    async with unit_of_work as active_unit_of_work:
        await active_unit_of_work.commit()

    session.commit.assert_awaited_once()
    session.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_unit_of_work_exit_without_commit_rolls_back() -> None:
    session = AsyncMock()
    session.__aenter__ = AsyncMock(return_value=session)
    session.__aexit__ = AsyncMock(return_value=None)
    session_factory = Mock(return_value=session)
    unit_of_work = SqlAlchemyUnitOfWork(session_factory=session_factory)

    async with unit_of_work:
        pass

    session.commit.assert_not_awaited()
    session.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_unit_of_work_exit_with_exception_rolls_back() -> None:
    session = AsyncMock()
    session.__aenter__ = AsyncMock(return_value=session)
    session.__aexit__ = AsyncMock(return_value=None)
    session_factory = Mock(return_value=session)
    unit_of_work = SqlAlchemyUnitOfWork(session_factory=session_factory)

    with pytest.raises(RuntimeError, match="boom"):
        async with unit_of_work:
            raise RuntimeError("boom")

    session.rollback.assert_awaited_once()


def test_unit_of_work_session_requires_active_context() -> None:
    unit_of_work = SqlAlchemyUnitOfWork(session_factory=Mock())

    with pytest.raises(UnitOfWorkError, match="not active"):
        _ = unit_of_work.session


@pytest.mark.asyncio
async def test_unit_of_work_commit_requires_active_context() -> None:
    unit_of_work = SqlAlchemyUnitOfWork(session_factory=Mock())

    with pytest.raises(UnitOfWorkError, match="not active"):
        await unit_of_work.commit()
