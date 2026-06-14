from datetime import timedelta

import pytest
from tests.unit.auth.application.conftest import FakeSessionRepository
from tests.unit.auth.conftest import SessionFactory

from modules.auth.application.commands.logout_command import LogoutCommand
from modules.auth.application.use_cases.logout_use_case import LogoutUseCase


@pytest.mark.asyncio
async def test_logout_revokes_active_session(logout_use_case: LogoutUseCase) -> None:
    session = SessionFactory.create(created_at=logout_use_case._clock.now())
    session_repository = FakeSessionRepository([session])
    use_case = LogoutUseCase(
        session_repository=session_repository,
        clock=logout_use_case._clock,
    )

    await use_case.execute(LogoutCommand(session_id=session.id))

    assert len(session_repository.saved) == 1
    assert session_repository.saved[0].is_revoked() is True
    assert session_repository.saved[0].revoked_at == logout_use_case._clock.now()


@pytest.mark.asyncio
async def test_logout_is_idempotent_for_missing_session(
    logout_use_case: LogoutUseCase,
) -> None:
    session_repository = FakeSessionRepository()
    use_case = LogoutUseCase(
        session_repository=session_repository,
        clock=logout_use_case._clock,
    )

    await use_case.execute(LogoutCommand(session_id=SessionFactory.build().id))

    assert session_repository.saved == []


@pytest.mark.asyncio
async def test_logout_is_idempotent_for_already_revoked_session(
    logout_use_case: LogoutUseCase,
) -> None:
    now = logout_use_case._clock.now()
    session = SessionFactory.create(created_at=now)
    session.revoke(at=now + timedelta(minutes=1))
    session_repository = FakeSessionRepository([session])
    use_case = LogoutUseCase(
        session_repository=session_repository,
        clock=logout_use_case._clock,
    )

    await use_case.execute(LogoutCommand(session_id=session.id))

    assert session_repository.saved == []
