from abc import ABC, abstractmethod
from uuid import UUID

from modules.auth.domain.entities.session import Session
from modules.auth.domain.value_objects.refresh_token_hash import RefreshTokenHash


class SessionRepository(ABC):
    @abstractmethod
    async def get_by_id(self, session_id: UUID) -> Session | None: ...

    @abstractmethod
    async def get_by_refresh_token_hash(
        self,
        refresh_token_hash: RefreshTokenHash,
    ) -> Session | None: ...

    @abstractmethod
    async def save(self, session: Session) -> None: ...

    @abstractmethod
    async def delete(self, session_id: UUID) -> None: ...
