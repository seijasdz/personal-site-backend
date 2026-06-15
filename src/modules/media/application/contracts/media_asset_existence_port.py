from abc import ABC, abstractmethod
from uuid import UUID


class MediaAssetExistencePort(ABC):
    @abstractmethod
    async def exists(self, media_asset_id: UUID) -> bool: ...
