from abc import ABC, abstractmethod

from core.database.pagination import PageRequest, PaginatedResult
from modules.projects.domain.read_models.public_project_read_models import (
    PublicProjectDetailReadModel,
    PublicProjectListFilters,
    PublicProjectListItemReadModel,
)


class PublicProjectReadRepository(ABC):
    @abstractmethod
    async def get_published_by_slug(
        self,
        slug: str,
    ) -> PublicProjectDetailReadModel | None: ...

    @abstractmethod
    async def list_published(
        self,
        page_request: PageRequest,
        filters: PublicProjectListFilters,
    ) -> PaginatedResult[PublicProjectListItemReadModel]: ...
