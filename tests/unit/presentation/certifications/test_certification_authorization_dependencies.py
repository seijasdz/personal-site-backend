from uuid import uuid4

import pytest

from modules.auth.domain.enums.user_role import UserRole
from modules.auth.presentation.models.current_user import CurrentUser
from modules.certifications.presentation.dependencies.authorization import (
    APPROVED_CONTENT_ROLES,
    require_content_access,
)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "role",
    [UserRole.SUPERADMIN, UserRole.ADMIN, UserRole.EDITOR],
)
async def test_require_content_access_allows_approved_roles(role: UserRole) -> None:
    user = CurrentUser(
        id=uuid4(),
        email="user@example.com",
        display_name="User",
        role=role,
        is_active=True,
    )

    result = await require_content_access(current_user=user)

    assert result == user


@pytest.mark.asyncio
async def test_require_content_access_denies_unapproved_role(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user = CurrentUser(
        id=uuid4(),
        email="editor@example.com",
        display_name="Editor User",
        role=UserRole.EDITOR,
        is_active=True,
    )
    monkeypatch.setattr(
        "modules.certifications.presentation.dependencies.authorization.APPROVED_CONTENT_ROLES",
        frozenset({UserRole.ADMIN}),
    )

    from modules.auth.application.exceptions.authorization_errors import (
        InsufficientRoleError,
    )

    with pytest.raises(InsufficientRoleError, match="not authorized for content"):
        await require_content_access(current_user=user)

    monkeypatch.setattr(
        "modules.certifications.presentation.dependencies.authorization.APPROVED_CONTENT_ROLES",
        APPROVED_CONTENT_ROLES,
    )
