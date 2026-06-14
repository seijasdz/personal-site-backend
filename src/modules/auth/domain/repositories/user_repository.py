from abc import ABC, abstractmethod
from uuid import UUID

from modules.auth.domain.entities.user import User
from modules.auth.domain.value_objects.email import Email


class UserRepository(ABC):
    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> User | None: ...

    @abstractmethod
    async def get_by_email(self, email: Email) -> User | None: ...

    @abstractmethod
    async def save(self, user: User) -> None: ...
