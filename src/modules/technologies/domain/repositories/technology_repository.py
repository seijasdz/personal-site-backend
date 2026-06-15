from abc import ABC, abstractmethod
from uuid import UUID

from core.database.pagination import PageRequest, PaginatedResult
from modules.technologies.domain.entities.technology import Technology


class TechnologyRepository(ABC):
    @abstractmethod
    async def get_by_id(self, technology_id: UUID) -> Technology | None: ...

    @abstractmethod
    async def get_by_slug(self, slug: str) -> Technology | None: ...

    @abstractmethod
    async def list_active(
        self, page_request: PageRequest
    ) -> PaginatedResult[Technology]: ...

    @abstractmethod
    async def save(self, technology: Technology) -> None: ...
