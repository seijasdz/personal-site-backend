from core.security.clock import Clock, SystemClock
from core.security.jwt.token_service import JwtTokenService
from core.security.refresh_token import RefreshTokenGenerator
from modules.auth.application.commands.refresh_session_command import (
    RefreshSessionCommand,
)
from modules.auth.application.contracts.refresh_token_hasher import RefreshTokenHasher
from modules.auth.application.dto.refresh_session_result import RefreshSessionResult
from modules.auth.application.exceptions.authentication_errors import (
    InactiveUserError,
    InvalidCredentialsError,
    SessionExpiredError,
    SessionRevokedError,
)
from modules.auth.domain.repositories.session_repository import SessionRepository
from modules.auth.domain.repositories.user_repository import UserRepository


class RefreshSessionUseCase:
    def __init__(
        self,
        *,
        user_repository: UserRepository,
        session_repository: SessionRepository,
        refresh_token_hasher: RefreshTokenHasher,
        jwt_token_service: JwtTokenService,
        clock: Clock | None = None,
    ) -> None:
        self._user_repository = user_repository
        self._session_repository = session_repository
        self._refresh_token_hasher = refresh_token_hasher
        self._jwt_token_service = jwt_token_service
        self._clock = clock or SystemClock()

    async def execute(self, command: RefreshSessionCommand) -> RefreshSessionResult:
        refresh_token_hash = self._refresh_token_hasher.hash(command.refresh_token)
        session = await self._session_repository.get_by_refresh_token_hash(
            refresh_token_hash
        )
        if session is None or not self._refresh_token_hasher.verify(
            command.refresh_token,
            session.refresh_token_hash,
        ):
            raise InvalidCredentialsError("Invalid refresh token.")

        now = self._clock.now()
        if session.is_revoked():
            raise SessionRevokedError("Session has been revoked.")
        if session.is_expired(at=now):
            raise SessionExpiredError("Session has expired.")

        user = await self._user_repository.get_by_id(session.user_id)
        if user is None or not user.is_active:
            raise InactiveUserError("User account is inactive.")

        new_refresh_token = RefreshTokenGenerator.generate()
        new_refresh_token_hash = self._refresh_token_hasher.hash(new_refresh_token)
        session.rotate_refresh_token(refresh_token_hash=new_refresh_token_hash, at=now)
        await self._session_repository.save(session)

        claims = self._jwt_token_service.build_access_token_claims(
            subject_id=user.id,
            role=user.role.value,
        )
        access_token = self._jwt_token_service.generate_access_token(claims)

        return RefreshSessionResult(
            access_token=access_token,
            refresh_token=new_refresh_token,
            access_token_expires_at=claims.expires_at,
        )
