from datetime import UTC, datetime, timedelta

import pytest
from tests.unit.auth.conftest import UserFactory

from modules.auth.domain.enums.user_role import UserRole
from modules.auth.domain.exceptions.identity_errors import (
    UserAlreadyActiveError,
    UserAlreadyInactiveError,
)


def test_create_user_starts_active_with_matching_timestamps() -> None:
    created_at = datetime(2026, 1, 1, tzinfo=UTC)

    user = UserFactory.create(created_at=created_at)

    assert user.is_active is True
    assert user.created_at == created_at
    assert user.updated_at == created_at


def test_assign_role_updates_role_and_timestamp() -> None:
    user = UserFactory.build(role=UserRole.EDITOR)
    updated_at = user.updated_at + timedelta(hours=1)

    user.assign_role(UserRole.ADMIN, at=updated_at)

    assert user.role is UserRole.ADMIN
    assert user.updated_at == updated_at


def test_deactivate_marks_user_inactive() -> None:
    user = UserFactory.build(is_active=True)
    updated_at = user.updated_at + timedelta(hours=1)

    user.deactivate(at=updated_at)

    assert user.is_active is False
    assert user.updated_at == updated_at


def test_activate_restores_active_state() -> None:
    user = UserFactory.build(is_active=False)
    updated_at = user.updated_at + timedelta(hours=1)

    user.activate(at=updated_at)

    assert user.is_active is True
    assert user.updated_at == updated_at


def test_activate_rejects_already_active_user() -> None:
    user = UserFactory.build(is_active=True)

    with pytest.raises(UserAlreadyActiveError, match="already active"):
        user.activate(at=datetime.now(UTC))


def test_deactivate_rejects_already_inactive_user() -> None:
    user = UserFactory.build(is_active=False)

    with pytest.raises(UserAlreadyInactiveError, match="already inactive"):
        user.deactivate(at=datetime.now(UTC))
