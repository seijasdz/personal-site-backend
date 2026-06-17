from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from infra.bootstrap.auth import (
    build_login_use_case,
    build_logout_use_case,
    build_refresh_session_use_case,
    build_session_repository,
    get_db_session,
)
from modules.auth.application.use_cases.login_use_case import LoginUseCase
from modules.auth.application.use_cases.refresh_session_use_case import (
    RefreshSessionUseCase,
)
from modules.auth.presentation.cookies.refresh_token_cookie import RefreshTokenCookie
from modules.auth.presentation.dependencies.authentication import get_current_user
from modules.auth.presentation.dependencies.refresh_token_cookie import (
    get_refresh_token_cookie_manager,
    require_refresh_token_from_cookie,
)
from modules.auth.presentation.mappers.auth_presentation_mapper import (
    AuthPresentationMapper,
)
from modules.auth.presentation.models.current_user import CurrentUser
from modules.auth.presentation.requests.auth_requests import (
    LoginRequest,
    LogoutRequest,
)
from modules.auth.presentation.responses.auth_responses import (
    CurrentUserResponse,
    LoginResponse,
    RefreshResponse,
)

router = APIRouter(prefix="/auth", tags=["auth"])

_AUTH_FLOW_DESCRIPTION = (
    "Access tokens are returned in JSON and must be sent via the "
    "`Authorization: Bearer <access_token>` header on protected routes. "
    "Refresh tokens are never returned in JSON. They are issued and rotated "
    "via an HttpOnly cookie named `refresh_token` (configurable). "
    "Clients must enable credentialed requests (`withCredentials: true` / "
    "`credentials: include`) so the browser sends the refresh cookie on "
    "`POST /auth/refresh` and receives updated cookies on login/refresh."
)


async def get_login_use_case(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> LoginUseCase:
    return build_login_use_case(session)


async def get_refresh_session_use_case(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> RefreshSessionUseCase:
    return build_refresh_session_use_case(session)


@router.post(
    "/login",
    response_model=LoginResponse,
    summary="Authenticate user",
    description=_AUTH_FLOW_DESCRIPTION,
    responses={
        200: {
            "description": "Successful login.",
            "headers": {
                "Set-Cookie": {
                    "description": (
                        "HttpOnly refresh token cookie. Not included in JSON."
                    ),
                    "schema": {"type": "string"},
                }
            },
        }
    },
)
async def login(
    login_request: LoginRequest,
    response: Response,
    login_use_case: Annotated[LoginUseCase, Depends(get_login_use_case)],
    refresh_token_cookie: Annotated[
        RefreshTokenCookie,
        Depends(get_refresh_token_cookie_manager),
    ],
) -> LoginResponse:
    command = AuthPresentationMapper.to_login_command(login_request)
    result = await login_use_case.execute(command)
    refresh_token_cookie.set(response, result.refresh_token)
    return AuthPresentationMapper.to_login_response(result)


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Logout and revoke session",
    description=(
        "Revokes the server session identified in the request body and clears "
        "the refresh token cookie."
    ),
    responses={
        204: {
            "description": "Session revoked and refresh cookie cleared.",
            "headers": {
                "Set-Cookie": {
                    "description": "Refresh token cookie invalidated (Max-Age=0).",
                    "schema": {"type": "string"},
                }
            },
        }
    },
)
async def logout(
    logout_request: LogoutRequest,
    response: Response,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
    refresh_token_cookie: Annotated[
        RefreshTokenCookie,
        Depends(get_refresh_token_cookie_manager),
    ],
) -> None:
    refresh_token_cookie.clear(response)
    session_repository = build_session_repository(session)
    stored_session = await session_repository.get_by_id(logout_request.session_id)
    if stored_session is None:
        return
    if stored_session.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Session does not belong to the authenticated user.",
        )
    logout_use_case = build_logout_use_case(session)
    await logout_use_case.execute(
        AuthPresentationMapper.to_logout_command(logout_request)
    )


@router.post(
    "/refresh",
    response_model=RefreshResponse,
    summary="Refresh access token",
    description=(
        "Reads the refresh token from the HttpOnly cookie, rotates it, and "
        "returns a new access token in JSON. No request body is required."
        f" {_AUTH_FLOW_DESCRIPTION}"
    ),
    responses={
        200: {
            "description": "Successful refresh with rotated refresh cookie.",
            "headers": {
                "Set-Cookie": {
                    "description": "Rotated HttpOnly refresh token cookie.",
                    "schema": {"type": "string"},
                }
            },
        },
        401: {
            "description": "Missing, invalid, expired, or revoked refresh token.",
        },
    },
)
async def refresh_session(
    response: Response,
    refresh_token: Annotated[str, Depends(require_refresh_token_from_cookie)],
    refresh_session_use_case: Annotated[
        RefreshSessionUseCase,
        Depends(get_refresh_session_use_case),
    ],
    refresh_token_cookie: Annotated[
        RefreshTokenCookie,
        Depends(get_refresh_token_cookie_manager),
    ],
) -> RefreshResponse:
    result = await refresh_session_use_case.execute(
        AuthPresentationMapper.to_refresh_command(refresh_token)
    )
    refresh_token_cookie.set(response, result.refresh_token)
    return AuthPresentationMapper.to_refresh_response(result)


@router.get("/me", response_model=CurrentUserResponse)
async def get_current_user_profile(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> CurrentUserResponse:
    return AuthPresentationMapper.to_current_user_response(current_user)
