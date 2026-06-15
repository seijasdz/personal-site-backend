from abc import ABC, abstractmethod
from uuid import UUID

from core.database.pagination import PageRequest, PaginatedResult
from modules.architecture.domain.entities.architecture_entry import ArchitectureEntry


class ArchitectureEntryRepository(ABC):
    @abstractmethod
    async def get_by_id(self, architecture_entry_id: UUID) -> ArchitectureEntry | None: ...  # noqa: E501

    @abstractmethod
    async def get_by_slug(self, slug: str) -> ArchitectureEntry | None: ...

    @abstractmethod
    async def exists(self, architecture_entry_id: UUID) -> bool: ...

    @abstractmethod
    async def list_architecture_entries(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[ArchitectureEntry]: ...

    @abstractmethod
    async def save(self, architecture_entry: ArchitectureEntry) -> None: ...
