from datetime import UTC, datetime
from uuid import UUID, uuid4

from modules.auth.domain.entities.session import Session
from modules.auth.domain.entities.user import User
from modules.auth.domain.enums.user_role import UserRole
from modules.auth.domain.value_objects.display_name import DisplayName
from modules.auth.domain.value_objects.email import Email
from modules.auth.domain.value_objects.password_hash import PasswordHash
from modules.auth.domain.value_objects.refresh_token_hash import RefreshTokenHash


def utc_now() -> datetime:
    return datetime.now(UTC)


class UserFactory:
    @staticmethod
    def build(
        *,
        id: UUID | None = None,
        email: str = "admin@example.com",
        display_name: str = "Admin User",
        password_hash: str = "hashed-password",
        role: UserRole = UserRole.ADMIN,
        is_active: bool = True,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> User:
        timestamp = created_at or utc_now()
        return User(
            id=id or uuid4(),
            email=Email(email),
            display_name=DisplayName(display_name),
            password_hash=PasswordHash(password_hash),
            role=role,
            is_active=is_active,
            created_at=timestamp,
            updated_at=updated_at or timestamp,
        )

    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        email: str = "admin@example.com",
        display_name: str = "Admin User",
        password_hash: str = "hashed-password",
        role: UserRole = UserRole.ADMIN,
        created_at: datetime | None = None,
    ) -> User:
        return User.create(
            id=id or uuid4(),
            email=Email(email),
            display_name=DisplayName(display_name),
            password_hash=PasswordHash(password_hash),
            role=role,
            created_at=created_at or utc_now(),
        )


class SessionFactory:
    @staticmethod
    def build(
        *,
        id: UUID | None = None,
        user_id: UUID | None = None,
        refresh_token_hash: str = "refresh-token-hash",
        expires_at: datetime | None = None,
        revoked_at: datetime | None = None,
        last_seen_at: datetime | None = None,
        created_at: datetime | None = None,
    ) -> Session:
        timestamp = created_at or utc_now()
        return Session(
            id=id or uuid4(),
            user_id=user_id or uuid4(),
            refresh_token_hash=RefreshTokenHash(refresh_token_hash),
            expires_at=expires_at or timestamp.replace(year=timestamp.year + 1),
            revoked_at=revoked_at,
            last_seen_at=last_seen_at,
            created_at=timestamp,
        )

    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        user_id: UUID | None = None,
        refresh_token_hash: str = "refresh-token-hash",
        expires_at: datetime | None = None,
        created_at: datetime | None = None,
    ) -> Session:
        timestamp = created_at or utc_now()
        return Session.create(
            id=id or uuid4(),
            user_id=user_id or uuid4(),
            refresh_token_hash=RefreshTokenHash(refresh_token_hash),
            expires_at=expires_at or timestamp.replace(year=timestamp.year + 1),
            created_at=timestamp,
        )
