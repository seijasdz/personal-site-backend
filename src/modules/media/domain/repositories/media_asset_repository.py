from abc import ABC, abstractmethod
from uuid import UUID

from core.database.pagination import PageRequest, PaginatedResult
from modules.media.domain.entities.media_asset import MediaAsset


class MediaAssetRepository(ABC):
    @abstractmethod
    async def get_by_id(self, media_id: UUID) -> MediaAsset | None: ...

    @abstractmethod
    async def get_published_by_id(self, media_id: UUID) -> MediaAsset | None: ...

    @abstractmethod
    async def list_media_assets(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[MediaAsset]: ...

    @abstractmethod
    async def save(self, media_asset: MediaAsset) -> None: ...
