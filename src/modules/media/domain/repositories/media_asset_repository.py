from abc import ABC, abstractmethod
from uuid import UUID

from modules.media.domain.entities.media_asset import MediaAsset


class MediaAssetRepository(ABC):
    @abstractmethod
    async def get_by_id(self, media_id: UUID) -> MediaAsset | None: ...

    @abstractmethod
    async def save(self, media_asset: MediaAsset) -> None: ...
