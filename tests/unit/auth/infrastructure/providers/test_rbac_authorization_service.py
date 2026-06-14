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


@pytest.fixture
def authorization_service() -> RbacAuthorizationService:
    return RbacAuthorizationService()


@pytest.mark.parametrize(
    ("subject_role", "required_role"),
    [
        (UserRole.SUPERADMIN, UserRole.SUPERADMIN),
        (UserRole.ADMIN, UserRole.ADMIN),
        (UserRole.EDITOR, UserRole.EDITOR),
    ],
)
def test_evaluate_allows_exact_role_match(
    authorization_service: RbacAuthorizationService,
    subject_role: UserRole,
    required_role: UserRole,
) -> None:
    request = AuthorizationRequest(
        subject_role=subject_role,
        required_role=required_role,
    )

    result = authorization_service.evaluate(request)

    assert result.authorized is True
    assert result.subject_role == subject_role
    assert result.required_role == required_role


@pytest.mark.parametrize(
    ("subject_role", "required_role"),
    [
        (UserRole.SUPERADMIN, UserRole.ADMIN),
        (UserRole.SUPERADMIN, UserRole.EDITOR),
        (UserRole.ADMIN, UserRole.SUPERADMIN),
        (UserRole.ADMIN, UserRole.EDITOR),
        (UserRole.EDITOR, UserRole.ADMIN),
        (UserRole.EDITOR, UserRole.SUPERADMIN),
    ],
)
def test_evaluate_denies_non_matching_roles(
    authorization_service: RbacAuthorizationService,
    subject_role: UserRole,
    required_role: UserRole,
) -> None:
    request = AuthorizationRequest(
        subject_role=subject_role,
        required_role=required_role,
    )

    result = authorization_service.evaluate(request)

    assert result.authorized is False
    assert result.subject_role == subject_role
    assert result.required_role == required_role


def test_enforce_allows_exact_role_match(
    authorization_service: RbacAuthorizationService,
) -> None:
    authorization_service.enforce(
        AuthorizationRequest(
            subject_role=UserRole.ADMIN,
            required_role=UserRole.ADMIN,
        )
    )


def test_enforce_raises_insufficient_role_error(
    authorization_service: RbacAuthorizationService,
) -> None:
    with pytest.raises(InsufficientRoleError, match="insufficient"):
        authorization_service.enforce(
            AuthorizationRequest(
                subject_role=UserRole.EDITOR,
                required_role=UserRole.ADMIN,
            )
        )


def test_insufficient_role_error_is_authorization_denied_error(
    authorization_service: RbacAuthorizationService,
) -> None:
    with pytest.raises(AuthorizationDeniedError):
        authorization_service.enforce(
            AuthorizationRequest(
                subject_role=UserRole.EDITOR,
                required_role=UserRole.SUPERADMIN,
            )
        )
