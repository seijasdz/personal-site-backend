from core.security.clock import Clock, SystemClock
from modules.auth.application.commands.logout_command import LogoutCommand
from modules.auth.domain.repositories.session_repository import SessionRepository


class LogoutUseCase:
    def __init__(
        self,
        *,
        session_repository: SessionRepository,
        clock: Clock | None = None,
    ) -> None:
        self._session_repository = session_repository
        self._clock = clock or SystemClock()

    async def execute(self, command: LogoutCommand) -> None:
        session = await self._session_repository.get_by_id(command.session_id)
        if session is None or session.is_revoked():
            return

        session.revoke(at=self._clock.now())
        await self._session_repository.save(session)
