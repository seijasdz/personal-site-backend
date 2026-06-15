from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from modules.media.domain.entities.media_asset import MediaAsset
from modules.media.domain.exceptions.media_errors import DuplicateMediaChecksumError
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
        try:
            model = await self._session.get(MediaAssetModel, media_asset.id)
            if model is None:
                self._session.add(MediaAssetMapper.to_model(media_asset))
            else:
                MediaAssetMapper.update_model(model, media_asset)
            await self._session.flush()
        except IntegrityError as error:
            raise _map_integrity_error(error) from error


def _map_integrity_error(error: IntegrityError) -> Exception:
    message = str(error.orig).lower()
    if "media_assets_checksum" in message or "checksum" in message:
        return DuplicateMediaChecksumError(
            "Media asset with the same checksum already exists."
        )
    return DuplicateMediaChecksumError("Media asset violates a uniqueness constraint.")
