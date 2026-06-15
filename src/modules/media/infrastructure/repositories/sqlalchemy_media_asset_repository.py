from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from modules.media.domain.entities.media_asset import MediaAsset
from modules.media.domain.repositories.media_asset_repository import (
    MediaAssetRepository,
)
from modules.media.infrastructure.database.media_asset_model import MediaAssetModel
from modules.media.infrastructure.mappers.media_asset_mapper import MediaAssetMapper


class SqlAlchemyMediaAssetRepository(MediaAssetRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, media_id: UUID) -> MediaAsset | None:
        statement = select(MediaAssetModel).where(
            MediaAssetModel.id == media_id,
            MediaAssetModel.deleted_at.is_(None),
        )
        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return MediaAssetMapper.to_domain(model)

    async def save(self, media_asset: MediaAsset) -> None:
        model = await self._session.get(MediaAssetModel, media_asset.id)
        if model is None:
            self._session.add(MediaAssetMapper.to_model(media_asset))
        else:
            MediaAssetMapper.update_model(model, media_asset)
        await self._session.flush()
