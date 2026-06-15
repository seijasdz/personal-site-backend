from typing import Annotated

from fastapi import Depends

from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.auth.domain.enums.user_role import UserRole
from modules.auth.presentation.dependencies.authentication import get_current_user
from modules.auth.presentation.models.current_user import CurrentUser

APPROVED_MEDIA_ROLES = frozenset(
    {
        UserRole.SUPERADMIN,
        UserRole.ADMIN,
        UserRole.EDITOR,
    }
)


async def require_media_access(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> CurrentUser:
    if current_user.role not in APPROVED_MEDIA_ROLES:
        raise InsufficientRoleError(
            f"Role '{current_user.role.value}' is not authorized for media operations."
        )
    return current_user
