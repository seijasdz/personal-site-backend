from core.security.clock import Clock, SystemClock
from core.security.jwt.token_service import JwtTokenService
from core.security.refresh_token import RefreshTokenGenerator
from core.uuid7 import uuid7
from modules.auth.application.commands.login_command import LoginCommand
from modules.auth.application.contracts.password_hasher import PasswordHasher
from modules.auth.application.contracts.refresh_token_hasher import RefreshTokenHasher
from modules.auth.application.dto.login_result import LoginResult
from modules.auth.application.exceptions.authentication_errors import (
    InactiveUserError,
    InvalidCredentialsError,
)
from modules.auth.domain.entities.session import Session
from modules.auth.domain.repositories.session_repository import SessionRepository
from modules.auth.domain.repositories.user_repository import UserRepository
from modules.auth.domain.value_objects.email import Email


class LoginUseCase:
    def __init__(
        self,
        *,
        user_repository: UserRepository,
        session_repository: SessionRepository,
        password_hasher: PasswordHasher,
        refresh_token_hasher: RefreshTokenHasher,
        jwt_token_service: JwtTokenService,
        clock: Clock | None = None,
    ) -> None:
        self._user_repository = user_repository
        self._session_repository = session_repository
        self._password_hasher = password_hasher
        self._refresh_token_hasher = refresh_token_hasher
        self._jwt_token_service = jwt_token_service
        self._clock = clock or SystemClock()

    async def execute(self, command: LoginCommand) -> LoginResult:
        email = Email(command.email)
        user = await self._user_repository.get_by_email(email)
        if user is None or not self._password_hasher.verify(
            command.password,
            user.password_hash,
        ):
            raise InvalidCredentialsError("Invalid email or password.")

        if not user.is_active:
            raise InactiveUserError("User account is inactive.")

        now = self._clock.now()
        refresh_token = RefreshTokenGenerator.generate()
        refresh_token_hash = self._refresh_token_hasher.hash(refresh_token)
        session = Session.create(
            id=uuid7(),
            user_id=user.id,
            refresh_token_hash=refresh_token_hash,
            expires_at=now + self._jwt_token_service.refresh_token_ttl,
            created_at=now,
        )
        await self._session_repository.save(session)

        claims = self._jwt_token_service.build_access_token_claims(
            subject_id=user.id,
            role=user.role.value,
        )
        access_token = self._jwt_token_service.generate_access_token(claims)

        return LoginResult(
            access_token=access_token,
            refresh_token=refresh_token,
            access_token_expires_at=claims.expires_at,
            session_id=session.id,
        )
