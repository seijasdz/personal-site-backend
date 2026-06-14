from datetime import UTC, datetime
from uuid import UUID

import pytest
from tests.helpers.settings import make_test_settings
from tests.unit.auth.conftest import UserFactory

from core.config import Settings
from core.security import Ed25519KeyLoader, JwtTokenService
from modules.auth.application.use_cases.login_use_case import LoginUseCase
from modules.auth.application.use_cases.logout_use_case import LogoutUseCase
from modules.auth.application.use_cases.refresh_session_use_case import (
    RefreshSessionUseCase,
)
from modules.auth.domain.entities.session import Session
from modules.auth.domain.entities.user import User
from modules.auth.domain.repositories.session_repository import SessionRepository
from modules.auth.domain.repositories.user_repository import UserRepository
from modules.auth.domain.value_objects.email import Email
from modules.auth.domain.value_objects.refresh_token_hash import RefreshTokenHash
from modules.auth.infrastructure.providers.argon2_password_hasher import (
    Argon2idPasswordHasher,
)
from modules.auth.infrastructure.providers.sha256_refresh_token_hasher import (
    Sha256RefreshTokenHasher,
)


class FixedClock:
    def __init__(self, fixed_time: datetime) -> None:
        self._fixed_time = fixed_time

    def now(self) -> datetime:
        return self._fixed_time


class FakeUserRepository(UserRepository):
    def __init__(self, users: list[User] | None = None) -> None:
        self._users = {user.id: user for user in users or []}
        self._users_by_email = {user.email.value: user for user in users or []}
        self.saved: list[User] = []

    async def get_by_id(self, user_id: UUID) -> User | None:
        return self._users.get(user_id)

    async def get_by_email(self, email: Email) -> User | None:
        return self._users_by_email.get(email.value)

    async def save(self, user: User) -> None:
        self._users[user.id] = user
        self._users_by_email[user.email.value] = user
        self.saved.append(user)


class FakeSessionRepository(SessionRepository):
    def __init__(self, sessions: list[Session] | None = None) -> None:
        self._sessions = {session.id: session for session in sessions or []}
        self._sessions_by_hash = {
            session.refresh_token_hash.value: session for session in sessions or []
        }
        self.saved: list[Session] = []
        self.deleted: list[UUID] = []

    async def get_by_id(self, session_id: UUID) -> Session | None:
        return self._sessions.get(session_id)

    async def get_by_refresh_token_hash(
        self,
        refresh_token_hash: RefreshTokenHash,
    ) -> Session | None:
        return self._sessions_by_hash.get(refresh_token_hash.value)

    async def save(self, session: Session) -> None:
        self._sessions[session.id] = session
        self._sessions_by_hash[session.refresh_token_hash.value] = session
        self.saved.append(session)

    async def delete(self, session_id: UUID) -> None:
        session = self._sessions.pop(session_id, None)
        if session is not None:
            self._sessions_by_hash.pop(session.refresh_token_hash.value, None)
        self.deleted.append(session_id)


@pytest.fixture
def auth_clock() -> FixedClock:
    return FixedClock(datetime.now(UTC))


@pytest.fixture
def jwt_settings() -> Settings:
    return make_test_settings()


@pytest.fixture
def jwt_token_service(
    jwt_settings: Settings,
    auth_clock: FixedClock,
) -> JwtTokenService:
    key_material = Ed25519KeyLoader.load(
        signing_key_path=jwt_settings.jwt_signing_key_path,
        verifying_key_path=jwt_settings.jwt_verifying_key_path,
    )
    return JwtTokenService(
        settings=jwt_settings,
        key_material=key_material,
        clock=auth_clock,
    )


@pytest.fixture
def password_hasher() -> Argon2idPasswordHasher:
    return Argon2idPasswordHasher()


@pytest.fixture
def refresh_token_hasher() -> Sha256RefreshTokenHasher:
    return Sha256RefreshTokenHasher()


@pytest.fixture
def active_user(
    password_hasher: Argon2idPasswordHasher,
    auth_clock: FixedClock,
) -> User:
    return UserFactory.build(
        email="login@example.com",
        password_hash=password_hasher.hash("correct-password").value,
        created_at=auth_clock.now(),
    )


@pytest.fixture
def login_use_case(
    password_hasher: Argon2idPasswordHasher,
    refresh_token_hasher: Sha256RefreshTokenHasher,
    jwt_token_service: JwtTokenService,
    auth_clock: FixedClock,
) -> LoginUseCase:
    return LoginUseCase(
        user_repository=FakeUserRepository(),
        session_repository=FakeSessionRepository(),
        password_hasher=password_hasher,
        refresh_token_hasher=refresh_token_hasher,
        jwt_token_service=jwt_token_service,
        clock=auth_clock,
    )


@pytest.fixture
def logout_use_case(auth_clock: FixedClock) -> LogoutUseCase:
    return LogoutUseCase(
        session_repository=FakeSessionRepository(),
        clock=auth_clock,
    )


@pytest.fixture
def refresh_session_use_case(
    refresh_token_hasher: Sha256RefreshTokenHasher,
    jwt_token_service: JwtTokenService,
    auth_clock: FixedClock,
) -> RefreshSessionUseCase:
    return RefreshSessionUseCase(
        user_repository=FakeUserRepository(),
        session_repository=FakeSessionRepository(),
        refresh_token_hasher=refresh_token_hasher,
        jwt_token_service=jwt_token_service,
        clock=auth_clock,
    )
