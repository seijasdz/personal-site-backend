from abc import ABC, abstractmethod
from uuid import UUID


class TechnologyExistencePort(ABC):
    @abstractmethod
    async def exists(self, technology_id: UUID) -> bool: ...
