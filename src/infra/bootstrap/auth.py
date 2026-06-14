from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from core.config import Settings, load_settings
from core.security import Ed25519KeyLoader, JwtTokenService
from infra.database.session import create_session_factory
from modules.auth.application.contracts.authorization_service import (
    AuthorizationService,
)
from modules.auth.application.use_cases.login_use_case import LoginUseCase
from modules.auth.application.use_cases.logout_use_case import LogoutUseCase
from modules.auth.application.use_cases.refresh_session_use_case import (
    RefreshSessionUseCase,
)
from modules.auth.domain.repositories.session_repository import SessionRepository
from modules.auth.domain.repositories.user_repository import UserRepository
from modules.auth.infrastructure.providers.argon2_password_hasher import (
    Argon2idPasswordHasher,
)
from modules.auth.infrastructure.providers.rbac_authorization_service import (
    RbacAuthorizationService,
)
from modules.auth.infrastructure.providers.sha256_refresh_token_hasher import (
    Sha256RefreshTokenHasher,
)
from modules.auth.infrastructure.repositories.sqlalchemy_session_repository import (
    SqlAlchemySessionRepository,
)
from modules.auth.infrastructure.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)


def get_settings() -> Settings:
    return load_settings()


def get_jwt_token_service() -> JwtTokenService:
    resolved_settings = load_settings()
    key_material = Ed25519KeyLoader.load(
        signing_key_path=resolved_settings.jwt_signing_key_path,
        verifying_key_path=resolved_settings.jwt_verifying_key_path,
    )
    return JwtTokenService(settings=resolved_settings, key_material=key_material)


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    return create_session_factory()


def get_authorization_service() -> AuthorizationService:
    return RbacAuthorizationService()


def get_password_hasher() -> Argon2idPasswordHasher:
    return Argon2idPasswordHasher()


def get_refresh_token_hasher() -> Sha256RefreshTokenHasher:
    return Sha256RefreshTokenHasher()


def build_user_repository(session: AsyncSession) -> UserRepository:
    return SqlAlchemyUserRepository(session)


def build_session_repository(session: AsyncSession) -> SessionRepository:
    return SqlAlchemySessionRepository(session)


def build_login_use_case(session: AsyncSession) -> LoginUseCase:
    return LoginUseCase(
        user_repository=build_user_repository(session),
        session_repository=build_session_repository(session),
        password_hasher=get_password_hasher(),
        refresh_token_hasher=get_refresh_token_hasher(),
        jwt_token_service=get_jwt_token_service(),
    )


def build_logout_use_case(session: AsyncSession) -> LogoutUseCase:
    return LogoutUseCase(
        session_repository=build_session_repository(session),
    )


def build_refresh_session_use_case(session: AsyncSession) -> RefreshSessionUseCase:
    return RefreshSessionUseCase(
        user_repository=build_user_repository(session),
        session_repository=build_session_repository(session),
        refresh_token_hasher=get_refresh_token_hasher(),
        jwt_token_service=get_jwt_token_service(),
    )


async def get_db_session() -> AsyncIterator[AsyncSession]:
    session_factory = get_session_factory()
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
