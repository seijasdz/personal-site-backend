from datetime import UTC, datetime
from uuid import uuid4

from tests.unit.presentation.auth.conftest import (
    FakeLoginUseCase,
    FakeRefreshSessionUseCase,
)

from modules.auth.application.commands.login_command import LoginCommand
from modules.auth.application.commands.refresh_session_command import (
    RefreshSessionCommand,
)
from modules.auth.application.dto.login_result import LoginResult
from modules.auth.application.dto.refresh_session_result import RefreshSessionResult
from modules.auth.application.exceptions.authentication_errors import (
    InactiveUserError,
    InvalidCredentialsError,
)
from modules.auth.presentation.routers.auth_router import (
    get_login_use_case,
    get_refresh_session_use_case,
)


def test_auth_routes_are_registered(auth_app) -> None:
    paths = auth_app.openapi()["paths"]

    assert "/api/v1/auth/login" in paths
    assert "/api/v1/auth/logout" in paths
    assert "/api/v1/auth/refresh" in paths
    assert "/api/v1/auth/me" in paths


def test_login_returns_tokens(auth_client, auth_app) -> None:
    session_id = uuid4()
    expires_at = datetime.now(UTC)
    fake_use_case = FakeLoginUseCase()

    async def execute(command: LoginCommand) -> LoginResult:
        assert command.email == "admin@example.com"
        assert command.password == "correct-password"
        return LoginResult(
            access_token="access-token",
            refresh_token="refresh-token",
            access_token_expires_at=expires_at,
            session_id=session_id,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    auth_app.dependency_overrides[get_login_use_case] = lambda: fake_use_case

    response = auth_client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "correct-password"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "access_token": "access-token",
        "refresh_token": "refresh-token",
        "token_type": "bearer",
        "access_token_expires_at": expires_at.isoformat().replace("+00:00", "Z"),
        "session_id": str(session_id),
    }


def test_login_returns_401_for_invalid_credentials(auth_client, auth_app) -> None:
    fake_use_case = FakeLoginUseCase()

    async def execute(_command: LoginCommand) -> LoginResult:
        raise InvalidCredentialsError("Invalid email or password.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    auth_app.dependency_overrides[get_login_use_case] = lambda: fake_use_case

    response = auth_client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "wrong-password"},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid email or password."}


def test_login_returns_401_for_inactive_user(auth_client, auth_app) -> None:
    fake_use_case = FakeLoginUseCase()

    async def execute(_command: LoginCommand) -> LoginResult:
        raise InactiveUserError("User account is inactive.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    auth_app.dependency_overrides[get_login_use_case] = lambda: fake_use_case

    response = auth_client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "correct-password"},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "User account is inactive."}


def test_refresh_returns_rotated_tokens(auth_client, auth_app) -> None:
    expires_at = datetime.now(UTC)
    fake_use_case = FakeRefreshSessionUseCase()

    async def execute(command: RefreshSessionCommand) -> RefreshSessionResult:
        assert command.refresh_token == "refresh-token"
        return RefreshSessionResult(
            access_token="new-access-token",
            refresh_token="new-refresh-token",
            access_token_expires_at=expires_at,
        )

    fake_use_case.execute = execute  # type: ignore[method-assign]
    auth_app.dependency_overrides[get_refresh_session_use_case] = lambda: fake_use_case

    response = auth_client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "refresh-token"},
    )

    assert response.status_code == 200
    assert response.json() == {
        "access_token": "new-access-token",
        "refresh_token": "new-refresh-token",
        "token_type": "bearer",
        "access_token_expires_at": expires_at.isoformat().replace("+00:00", "Z"),
    }


def test_refresh_returns_401_for_invalid_token(auth_client, auth_app) -> None:
    fake_use_case = FakeRefreshSessionUseCase()

    async def execute(_command: RefreshSessionCommand) -> RefreshSessionResult:
        raise InvalidCredentialsError("Invalid refresh token.")

    fake_use_case.execute = execute  # type: ignore[method-assign]
    auth_app.dependency_overrides[get_refresh_session_use_case] = lambda: fake_use_case

    response = auth_client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": "invalid-token"},
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid refresh token."}
