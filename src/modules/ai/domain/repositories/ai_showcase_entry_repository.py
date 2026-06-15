from abc import ABC, abstractmethod
from uuid import UUID

from core.database.pagination import PageRequest, PaginatedResult
from modules.ai.domain.entities.ai_showcase_entry import AiShowcaseEntry


class AiShowcaseEntryRepository(ABC):
    @abstractmethod
    async def get_by_id(self, ai_showcase_entry_id: UUID) -> AiShowcaseEntry | None: ...  # noqa: E501

    @abstractmethod
    async def get_by_slug(self, slug: str) -> AiShowcaseEntry | None: ...

    @abstractmethod
    async def exists(self, ai_showcase_entry_id: UUID) -> bool: ...

    @abstractmethod
    async def list_ai_showcase_entries(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[AiShowcaseEntry]: ...

    @abstractmethod
    async def save(self, ai_showcase_entry: AiShowcaseEntry) -> None: ...
