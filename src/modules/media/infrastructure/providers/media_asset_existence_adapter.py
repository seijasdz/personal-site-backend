from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.media.infrastructure.repositories.sqlalchemy_media_asset_repository import (  # noqa: E501
    SqlAlchemyMediaAssetRepository,
)


class MediaAssetExistenceAdapter(MediaAssetExistencePort):
    def __init__(
        self,
        session_factory: async_sessionmaker[AsyncSession],
    ) -> None:
        self._session_factory = session_factory

    async def exists(self, media_asset_id: UUID) -> bool:
        async with self._session_factory() as session:
            repository = SqlAlchemyMediaAssetRepository(session)
            media_asset = await repository.get_by_id(media_asset_id)
            return media_asset is not None
