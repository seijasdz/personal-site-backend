from abc import ABC, abstractmethod

from core.database.pagination import PageRequest, PaginatedResult
from modules.ai.domain.read_models.public_ai_showcase_entry_read_models import (
    PublicAiShowcaseEntryDetailReadModel,
    PublicAiShowcaseEntryListFilters,
    PublicAiShowcaseEntryListItemReadModel,
)


class PublicAiShowcaseEntryReadRepository(ABC):
    @abstractmethod
    async def get_published_by_slug(
        self,
        slug: str,
    ) -> PublicAiShowcaseEntryDetailReadModel | None: ...

    @abstractmethod
    async def list_published(
        self,
        page_request: PageRequest,
        filters: PublicAiShowcaseEntryListFilters,
    ) -> PaginatedResult[PublicAiShowcaseEntryListItemReadModel]: ...
