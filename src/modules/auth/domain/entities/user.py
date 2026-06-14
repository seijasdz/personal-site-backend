from __future__ import annotations

from datetime import datetime
from uuid import UUID

from modules.auth.domain.enums.user_role import UserRole
from modules.auth.domain.exceptions.identity_errors import (
    UserAlreadyActiveError,
    UserAlreadyInactiveError,
)
from modules.auth.domain.value_objects.display_name import DisplayName
from modules.auth.domain.value_objects.email import Email
from modules.auth.domain.value_objects.password_hash import PasswordHash


class User:
    def __init__(
        self,
        *,
        id: UUID,
        email: Email,
        display_name: DisplayName,
        password_hash: PasswordHash,
        role: UserRole,
        is_active: bool,
        created_at: datetime,
        updated_at: datetime,
    ) -> None:
        self._id = id
        self._email = email
        self._display_name = display_name
        self._password_hash = password_hash
        self._role = role
        self._is_active = is_active
        self._created_at = created_at
        self._updated_at = updated_at

    @classmethod
    def create(
        cls,
        *,
        id: UUID,
        email: Email,
        display_name: DisplayName,
        password_hash: PasswordHash,
        role: UserRole,
        created_at: datetime,
    ) -> User:
        return cls(
            id=id,
            email=email,
            display_name=display_name,
            password_hash=password_hash,
            role=role,
            is_active=True,
            created_at=created_at,
            updated_at=created_at,
        )

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def email(self) -> Email:
        return self._email

    @property
    def display_name(self) -> DisplayName:
        return self._display_name

    @property
    def password_hash(self) -> PasswordHash:
        return self._password_hash

    @property
    def role(self) -> UserRole:
        return self._role

    @property
    def is_active(self) -> bool:
        return self._is_active

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    def assign_role(self, role: UserRole, *, at: datetime) -> None:
        self._role = role
        self._updated_at = at

    def activate(self, *, at: datetime) -> None:
        if self._is_active:
            raise UserAlreadyActiveError("User is already active.")
        self._is_active = True
        self._updated_at = at

    def deactivate(self, *, at: datetime) -> None:
        if not self._is_active:
            raise UserAlreadyInactiveError("User is already inactive.")
        self._is_active = False
        self._updated_at = at
