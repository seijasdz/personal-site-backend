from abc import ABC, abstractmethod
from uuid import UUID

from modules.auth.domain.entities.session import Session


class SessionRepository(ABC):
    @abstractmethod
    async def get_by_id(self, session_id: UUID) -> Session | None: ...

    @abstractmethod
    async def save(self, session: Session) -> None: ...

    @abstractmethod
    async def delete(self, session_id: UUID) -> None: ...
