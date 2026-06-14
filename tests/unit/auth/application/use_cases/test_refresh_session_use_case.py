from datetime import timedelta

import pytest
from tests.unit.auth.application.conftest import (
    FakeSessionRepository,
    FakeUserRepository,
)
from tests.unit.auth.conftest import SessionFactory

from core.security import JwtTokenService
from modules.auth.application.commands.refresh_session_command import (
    RefreshSessionCommand,
)
from modules.auth.application.exceptions.authentication_errors import (
    InactiveUserError,
    InvalidCredentialsError,
    SessionExpiredError,
    SessionRevokedError,
)
from modules.auth.application.use_cases.refresh_session_use_case import (
    RefreshSessionUseCase,
)
from modules.auth.domain.entities.user import User
from modules.auth.infrastructure.providers.sha256_refresh_token_hasher import (
    Sha256RefreshTokenHasher,
)


def _build_refresh_use_case(
    *,
    user: User,
    refresh_token: str,
    refresh_token_hasher: Sha256RefreshTokenHasher,
    jwt_token_service: JwtTokenService,
    clock,
) -> tuple[RefreshSessionUseCase, FakeSessionRepository]:
    session = SessionFactory.create(
        user_id=user.id,
        refresh_token_hash=refresh_token_hasher.hash(refresh_token).value,
        created_at=clock.now(),
        expires_at=clock.now() + timedelta(days=7),
    )
    session_repository = FakeSessionRepository([session])
    use_case = RefreshSessionUseCase(
        user_repository=FakeUserRepository([user]),
        session_repository=session_repository,
        refresh_token_hasher=refresh_token_hasher,
        jwt_token_service=jwt_token_service,
        clock=clock,
    )
    return use_case, session_repository


@pytest.mark.asyncio
async def test_refresh_rotates_refresh_token_and_returns_new_access_token(
    active_user: User,
    refresh_token_hasher: Sha256RefreshTokenHasher,
    jwt_token_service: JwtTokenService,
    refresh_session_use_case: RefreshSessionUseCase,
) -> None:
    refresh_token = "initial-refresh-token"
    use_case, session_repository = _build_refresh_use_case(
        user=active_user,
        refresh_token=refresh_token,
        refresh_token_hasher=refresh_token_hasher,
        jwt_token_service=jwt_token_service,
        clock=refresh_session_use_case._clock,
    )

    result = await use_case.execute(RefreshSessionCommand(refresh_token=refresh_token))

    assert result.access_token
    assert result.refresh_token != refresh_token
    assert len(session_repository.saved) == 1
    saved_session = session_repository.saved[0]
    assert refresh_token_hasher.verify(
        result.refresh_token,
        saved_session.refresh_token_hash,
    )
    assert not refresh_token_hasher.verify(
        refresh_token,
        saved_session.refresh_token_hash,
    )
    claims = jwt_token_service.validate_access_token(result.access_token)
    assert claims.subject_id == active_user.id


@pytest.mark.asyncio
async def test_refresh_rejects_invalid_refresh_token(
    active_user: User,
    refresh_token_hasher: Sha256RefreshTokenHasher,
    jwt_token_service: JwtTokenService,
    refresh_session_use_case: RefreshSessionUseCase,
) -> None:
    use_case, _ = _build_refresh_use_case(
        user=active_user,
        refresh_token="initial-refresh-token",
        refresh_token_hasher=refresh_token_hasher,
        jwt_token_service=jwt_token_service,
        clock=refresh_session_use_case._clock,
    )

    with pytest.raises(InvalidCredentialsError, match="Invalid refresh token"):
        await use_case.execute(RefreshSessionCommand(refresh_token="wrong-token"))


@pytest.mark.asyncio
async def test_refresh_rejects_revoked_session(
    active_user: User,
    refresh_token_hasher: Sha256RefreshTokenHasher,
    jwt_token_service: JwtTokenService,
    refresh_session_use_case: RefreshSessionUseCase,
) -> None:
    refresh_token = "initial-refresh-token"
    use_case, session_repository = _build_refresh_use_case(
        user=active_user,
        refresh_token=refresh_token,
        refresh_token_hasher=refresh_token_hasher,
        jwt_token_service=jwt_token_service,
        clock=refresh_session_use_case._clock,
    )
    session = next(iter(session_repository._sessions.values()))
    session.revoke(at=refresh_session_use_case._clock.now())

    with pytest.raises(SessionRevokedError, match="revoked"):
        await use_case.execute(RefreshSessionCommand(refresh_token=refresh_token))


@pytest.mark.asyncio
async def test_refresh_rejects_expired_session(
    active_user: User,
    refresh_token_hasher: Sha256RefreshTokenHasher,
    jwt_token_service: JwtTokenService,
    refresh_session_use_case: RefreshSessionUseCase,
) -> None:
    refresh_token = "initial-refresh-token"
    clock = refresh_session_use_case._clock
    session = SessionFactory.create(
        user_id=active_user.id,
        refresh_token_hash=refresh_token_hasher.hash(refresh_token).value,
        created_at=clock.now() - timedelta(days=8),
        expires_at=clock.now() - timedelta(hours=1),
    )
    use_case = RefreshSessionUseCase(
        user_repository=FakeUserRepository([active_user]),
        session_repository=FakeSessionRepository([session]),
        refresh_token_hasher=refresh_token_hasher,
        jwt_token_service=jwt_token_service,
        clock=clock,
    )

    with pytest.raises(SessionExpiredError, match="expired"):
        await use_case.execute(RefreshSessionCommand(refresh_token=refresh_token))


@pytest.mark.asyncio
async def test_refresh_rejects_inactive_user(
    active_user: User,
    refresh_token_hasher: Sha256RefreshTokenHasher,
    jwt_token_service: JwtTokenService,
    refresh_session_use_case: RefreshSessionUseCase,
) -> None:
    refresh_token = "initial-refresh-token"
    active_user.deactivate(at=refresh_session_use_case._clock.now())
    use_case, _ = _build_refresh_use_case(
        user=active_user,
        refresh_token=refresh_token,
        refresh_token_hasher=refresh_token_hasher,
        jwt_token_service=jwt_token_service,
        clock=refresh_session_use_case._clock,
    )

    with pytest.raises(InactiveUserError, match="inactive"):
        await use_case.execute(RefreshSessionCommand(refresh_token=refresh_token))
