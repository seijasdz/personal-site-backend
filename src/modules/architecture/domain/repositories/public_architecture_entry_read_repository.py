from abc import ABC, abstractmethod

from core.database.pagination import PageRequest, PaginatedResult
from modules.architecture.domain.read_models.public_architecture_entry_read_models import (
    PublicArchitectureEntryDetailReadModel,
    PublicArchitectureEntryListFilters,
    PublicArchitectureEntryListItemReadModel,
)


class PublicArchitectureEntryReadRepository(ABC):
    @abstractmethod
    async def get_published_by_slug(
        self,
        slug: str,
    ) -> PublicArchitectureEntryDetailReadModel | None: ...

    @abstractmethod
    async def list_published(
        self,
        page_request: PageRequest,
        filters: PublicArchitectureEntryListFilters,
    ) -> PaginatedResult[PublicArchitectureEntryListItemReadModel]: ...
