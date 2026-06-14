from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Depends

from infra.bootstrap.auth import get_authorization_service
from modules.auth.application.contracts.authorization_service import (
    AuthorizationService,
)
from modules.auth.application.dto.authorization_request import AuthorizationRequest
from modules.auth.domain.enums.user_role import UserRole
from modules.auth.presentation.dependencies.authentication import get_current_user
from modules.auth.presentation.models.current_user import CurrentUser


def require_role(required_role: UserRole) -> Callable[..., Awaitable[CurrentUser]]:
    async def _require_role(
        current_user: Annotated[CurrentUser, Depends(get_current_user)],
        authorization_service: Annotated[
            AuthorizationService,
            Depends(get_authorization_service),
        ],
    ) -> CurrentUser:
        authorization_service.enforce(
            AuthorizationRequest(
                subject_role=current_user.role,
                required_role=required_role,
            )
        )
        return current_user

    return _require_role
