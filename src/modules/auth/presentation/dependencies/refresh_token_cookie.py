from typing import Annotated

from fastapi import Depends, HTTPException, Request, status

from core.config import Settings
from infra.bootstrap.auth import get_settings
from modules.auth.presentation.cookies.refresh_token_cookie import RefreshTokenCookie


def get_refresh_token_cookie_manager(
    settings: Annotated[Settings, Depends(get_settings)],
) -> RefreshTokenCookie:
    return RefreshTokenCookie(settings)


async def require_refresh_token_from_cookie(
    request: Request,
    settings: Annotated[Settings, Depends(get_settings)],
) -> str:
    refresh_token = request.cookies.get(settings.auth_refresh_token_cookie_name)
    if refresh_token is None or not refresh_token.strip():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing refresh token cookie.",
        )
    return refresh_token
