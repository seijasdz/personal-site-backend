import pytest
from tests.unit.auth.application.conftest import (
    FakeSessionRepository,
    FakeUserRepository,
)

from core.security import JwtTokenService
from modules.auth.application.commands.login_command import LoginCommand
from modules.auth.application.exceptions.authentication_errors import (
    InactiveUserError,
    InvalidCredentialsError,
)
from modules.auth.application.use_cases.login_use_case import LoginUseCase
from modules.auth.domain.entities.user import User
from modules.auth.infrastructure.providers.argon2_password_hasher import (
    Argon2idPasswordHasher,
)
from modules.auth.infrastructure.providers.sha256_refresh_token_hasher import (
    Sha256RefreshTokenHasher,
)


@pytest.mark.asyncio
async def test_login_creates_session_and_returns_tokens(
    active_user: User,
    password_hasher: Argon2idPasswordHasher,
    refresh_token_hasher: Sha256RefreshTokenHasher,
    jwt_token_service: JwtTokenService,
    login_use_case: LoginUseCase,
) -> None:
    user_repository = FakeUserRepository([active_user])
    session_repository = FakeSessionRepository()
    use_case = LoginUseCase(
        user_repository=user_repository,
        session_repository=session_repository,
        password_hasher=password_hasher,
        refresh_token_hasher=refresh_token_hasher,
        jwt_token_service=jwt_token_service,
        clock=login_use_case._clock,
    )

    result = await use_case.execute(
        LoginCommand(email="login@example.com", password="correct-password")
    )

    assert result.access_token
    assert result.refresh_token
    assert result.session_id
    assert result.session_id.version == 7
    assert len(session_repository.saved) == 1
    saved_session = session_repository.saved[0]
    assert saved_session.id.version == 7
    assert refresh_token_hasher.verify(
        result.refresh_token,
        saved_session.refresh_token_hash,
    )
    claims = jwt_token_service.validate_access_token(result.access_token)
    assert claims.subject_id == active_user.id
    assert claims.role == active_user.role.value


@pytest.mark.asyncio
async def test_login_rejects_invalid_credentials(
    active_user: User,
    login_use_case: LoginUseCase,
) -> None:
    login_use_case._user_repository = FakeUserRepository([active_user])

    with pytest.raises(InvalidCredentialsError, match="Invalid email or password"):
        await login_use_case.execute(
            LoginCommand(email="login@example.com", password="wrong-password")
        )


@pytest.mark.asyncio
async def test_login_rejects_unknown_email(login_use_case: LoginUseCase) -> None:
    with pytest.raises(InvalidCredentialsError, match="Invalid email or password"):
        await login_use_case.execute(
            LoginCommand(email="missing@example.com", password="any-password")
        )


@pytest.mark.asyncio
async def test_login_rejects_inactive_user(
    active_user: User,
    login_use_case: LoginUseCase,
) -> None:
    active_user.deactivate(at=login_use_case._clock.now())
    login_use_case._user_repository = FakeUserRepository([active_user])

    with pytest.raises(InactiveUserError, match="inactive"):
        await login_use_case.execute(
            LoginCommand(email="login@example.com", password="correct-password")
        )
