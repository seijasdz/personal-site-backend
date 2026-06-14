from uuid import uuid4

import pytest

from modules.auth.application.dto.authorization_request import AuthorizationRequest
from modules.auth.application.exceptions.authorization_errors import (
    AuthorizationDeniedError,
    InsufficientRoleError,
)
from modules.auth.domain.enums.user_role import UserRole
from modules.auth.infrastructure.providers.rbac_authorization_service import (
    RbacAuthorizationService,
)
from modules.auth.presentation.dependencies.authorization import require_role
from modules.auth.presentation.models.current_user import CurrentUser


@pytest.fixture
def admin_user() -> CurrentUser:
    return CurrentUser(
        id=uuid4(),
        email="admin@example.com",
        display_name="Admin User",
        role=UserRole.ADMIN,
        is_active=True,
    )


@pytest.mark.asyncio
async def test_require_role_allows_matching_role(admin_user: CurrentUser) -> None:
    dependency = require_role(UserRole.ADMIN)
    authorization_service = RbacAuthorizationService()

    result = await dependency(
        current_user=admin_user,
        authorization_service=authorization_service,
    )

    assert result == admin_user


@pytest.mark.asyncio
async def test_require_role_raises_for_insufficient_role(
    admin_user: CurrentUser,
) -> None:
    dependency = require_role(UserRole.SUPERADMIN)
    authorization_service = RbacAuthorizationService()

    with pytest.raises(InsufficientRoleError):
        await dependency(
            current_user=admin_user,
            authorization_service=authorization_service,
        )


@pytest.mark.asyncio
async def test_require_role_uses_authorization_service_contract(
    admin_user: CurrentUser,
) -> None:
    class TrackingAuthorizationService(RbacAuthorizationService):
        def __init__(self) -> None:
            self.requests: list[AuthorizationRequest] = []

        def enforce(self, request: AuthorizationRequest) -> None:
            self.requests.append(request)
            super().enforce(request)

    dependency = require_role(UserRole.ADMIN)
    authorization_service = TrackingAuthorizationService()

    await dependency(
        current_user=admin_user,
        authorization_service=authorization_service,
    )

    assert authorization_service.requests == [
        AuthorizationRequest(
            subject_role=UserRole.ADMIN,
            required_role=UserRole.ADMIN,
        )
    ]


@pytest.mark.asyncio
async def test_require_role_denial_is_authorization_denied_error(
    admin_user: CurrentUser,
) -> None:
    dependency = require_role(UserRole.SUPERADMIN)
    authorization_service = RbacAuthorizationService()

    with pytest.raises(AuthorizationDeniedError):
        await dependency(
            current_user=admin_user,
            authorization_service=authorization_service,
        )
