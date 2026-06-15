from typing import Annotated

from fastapi import Depends

from modules.auth.application.exceptions.authorization_errors import (
    InsufficientRoleError,
)
from modules.auth.domain.enums.user_role import UserRole
from modules.auth.presentation.dependencies.authentication import get_current_user
from modules.auth.presentation.models.current_user import CurrentUser

APPROVED_CONTENT_ROLES = frozenset(
    {
        UserRole.SUPERADMIN,
        UserRole.ADMIN,
        UserRole.EDITOR,
    }
)


async def require_content_access(
    current_user: Annotated[CurrentUser, Depends(get_current_user)],
) -> CurrentUser:
    if current_user.role not in APPROVED_CONTENT_ROLES:
        raise InsufficientRoleError(
            "Role "
            f"'{current_user.role.value}' is not authorized for content operations."
        )
    return current_user
