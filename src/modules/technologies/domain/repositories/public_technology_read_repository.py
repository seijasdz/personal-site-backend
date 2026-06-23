from abc import ABC, abstractmethod

from core.database.pagination import PageRequest, PaginatedResult
from modules.technologies.domain.read_models.public_technology_read_models import (
    PublicTechnologyDetailReadModel,
    PublicTechnologyListItemReadModel,
)


class PublicTechnologyReadRepository(ABC):
    @abstractmethod
    async def get_by_slug(self, slug: str) -> PublicTechnologyDetailReadModel | None: ...

    @abstractmethod
    async def list_technologies(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[PublicTechnologyListItemReadModel]: ...
