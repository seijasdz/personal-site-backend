from modules.auth.application.commands.login_command import LoginCommand
from modules.auth.application.commands.logout_command import LogoutCommand
from modules.auth.application.commands.refresh_session_command import (
    RefreshSessionCommand,
)
from modules.auth.application.dto.login_result import LoginResult
from modules.auth.application.dto.refresh_session_result import RefreshSessionResult
from modules.auth.domain.entities.user import User
from modules.auth.presentation.models.current_user import CurrentUser
from modules.auth.presentation.requests.auth_requests import (
    LoginRequest,
    LogoutRequest,
    RefreshRequest,
)
from modules.auth.presentation.responses.auth_responses import (
    CurrentUserResponse,
    LoginResponse,
    RefreshResponse,
)


class AuthPresentationMapper:
    @staticmethod
    def to_login_command(request: LoginRequest) -> LoginCommand:
        return LoginCommand(email=str(request.email), password=request.password)

    @staticmethod
    def to_refresh_command(request: RefreshRequest) -> RefreshSessionCommand:
        return RefreshSessionCommand(refresh_token=request.refresh_token)

    @staticmethod
    def to_logout_command(request: LogoutRequest) -> LogoutCommand:
        return LogoutCommand(session_id=request.session_id)

    @staticmethod
    def to_login_response(result: LoginResult) -> LoginResponse:
        return LoginResponse(
            access_token=result.access_token,
            refresh_token=result.refresh_token,
            access_token_expires_at=result.access_token_expires_at,
            session_id=result.session_id,
        )

    @staticmethod
    def to_refresh_response(result: RefreshSessionResult) -> RefreshResponse:
        return RefreshResponse(
            access_token=result.access_token,
            refresh_token=result.refresh_token,
            access_token_expires_at=result.access_token_expires_at,
        )

    @staticmethod
    def to_current_user(user: User) -> CurrentUser:
        return CurrentUser(
            id=user.id,
            email=user.email.value,
            display_name=user.display_name.value,
            role=user.role,
            is_active=user.is_active,
        )

    @staticmethod
    def to_current_user_response(current_user: CurrentUser) -> CurrentUserResponse:
        return CurrentUserResponse(
            id=current_user.id,
            email=current_user.email,
            display_name=current_user.display_name,
            role=current_user.role,
            is_active=current_user.is_active,
        )
