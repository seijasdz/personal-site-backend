from abc import ABC, abstractmethod
from uuid import UUID

from core.database.pagination import PageRequest, PaginatedResult
from modules.experience.domain.entities.experience_entry import ExperienceEntry


class ExperienceEntryRepository(ABC):
    @abstractmethod
    async def get_by_id(self, experience_id: UUID) -> ExperienceEntry | None: ...

    @abstractmethod
    async def list_entries(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[ExperienceEntry]: ...

    @abstractmethod
    async def save(self, experience_entry: ExperienceEntry) -> None: ...

    @abstractmethod
    async def delete(self, experience_id: UUID) -> None: ...
