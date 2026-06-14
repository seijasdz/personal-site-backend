from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from core.security import JwtTokenService
from core.security.exceptions import (
    ExpiredTokenError,
    InvalidTokenError,
    SignatureValidationError,
)
from core.security.jwt.claims import AccessTokenClaims
from infra.bootstrap.auth import (
    build_user_repository,
    get_db_session,
    get_jwt_token_service,
)
from modules.auth.application.exceptions.authentication_errors import (
    InactiveUserError,
)
from modules.auth.presentation.mappers.auth_presentation_mapper import (
    AuthPresentationMapper,
)
from modules.auth.presentation.models.current_user import CurrentUser

bearer_scheme = HTTPBearer(auto_error=False)


async def get_access_token_claims(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
    jwt_token_service: Annotated[JwtTokenService, Depends(get_jwt_token_service)],
) -> AccessTokenClaims:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid authorization credentials.",
        )

    try:
        return jwt_token_service.validate_access_token(credentials.credentials)
    except ExpiredTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token has expired.",
        ) from exc
    except SignatureValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token signature is invalid.",
        ) from exc
    except InvalidTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token is invalid.",
        ) from exc


async def get_current_user(
    claims: Annotated[AccessTokenClaims, Depends(get_access_token_claims)],
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> CurrentUser:
    user_repository = build_user_repository(session)
    user = await user_repository.get_by_id(claims.subject_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authenticated user was not found.",
        )
    if not user.is_active:
        raise InactiveUserError("User account is inactive.")
    return AuthPresentationMapper.to_current_user(user)
