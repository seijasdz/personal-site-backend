from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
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
from modules.auth.presentation.dependencies.authentication import get_current_user
from modules.auth.presentation.mappers.auth_presentation_mapper import (
    AuthPresentationMapper,
)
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

router = APIRouter(prefix="/auth", tags=["auth"])


async def get_login_use_case(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> LoginUseCase:
    return build_login_use_case(session)


async def get_refresh_session_use_case(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> RefreshSessionUseCase:
    return build_refresh_session_use_case(session)


@router.post("/login", response_model=LoginResponse)
async def login(
    login_request: LoginRequest,
    login_use_case: Annotated[LoginUseCase, Depends(get_login_use_case)],
) -> LoginResponse:
    command = AuthPresentationMapper.to_login_command(login_request)
    result = await login_use_case.execute(command)
    return AuthPresentationMapper.to_login_response(result)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    logout_request: LogoutRequest,
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> None:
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


@router.post("/refresh", response_model=RefreshResponse)
async def refresh_session(
    refresh_request: RefreshRequest,
    refresh_session_use_case: Annotated[
        RefreshSessionUseCase,
        Depends(get_refresh_session_use_case),
    ],
) -> RefreshResponse:
    result = await refresh_session_use_case.execute(
        AuthPresentationMapper.to_refresh_command(refresh_request)
    )
    return AuthPresentationMapper.to_refresh_response(result)


@router.get("/me", response_model=CurrentUserResponse)
async def get_current_user_profile(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> CurrentUserResponse:
    return AuthPresentationMapper.to_current_user_response(current_user)
