from abc import ABC, abstractmethod
from uuid import UUID

from core.database.pagination import PageRequest, PaginatedResult
from modules.services.domain.entities.service import Service


class ServiceRepository(ABC):
    @abstractmethod
    async def get_by_id(self, service_id: UUID) -> Service | None: ...

    @abstractmethod
    async def get_by_slug(self, slug: str) -> Service | None: ...

    @abstractmethod
    async def list_services(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[Service]: ...

    @abstractmethod
    async def save(self, service: Service) -> None: ...

    @abstractmethod
    async def delete(self, service_id: UUID) -> None: ...
