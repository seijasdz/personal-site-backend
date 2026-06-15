from __future__ import annotations

from collections.abc import Callable

from sqlalchemy.ext.asyncio import AsyncSession

from core.database.unit_of_work import UnitOfWork
from core.storage.exceptions import ObjectNotFoundError
from core.storage.storage_port import StoragePort
from modules.media.application.dto.get_media_result import GetMediaResult
from modules.media.application.exceptions.media_application_errors import (
    MediaNotFoundError,
)
from modules.media.application.queries.get_media_query import GetMediaQuery
from modules.media.domain.repositories.media_asset_repository import (
    MediaAssetRepository,
)
from modules.media.infrastructure.repositories.sqlalchemy_media_asset_repository import (  # noqa: E501
    SqlAlchemyMediaAssetRepository,
)


class GetMediaUseCase:
    def __init__(
        self,
        *,
        storage_port: StoragePort,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: Callable[
            [AsyncSession],
            MediaAssetRepository,
        ] = SqlAlchemyMediaAssetRepository,
    ) -> None:
        self._storage_port = storage_port
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetMediaQuery) -> GetMediaResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            media_asset = await repository.get_by_id(query.media_id)

        if media_asset is None:
            raise MediaNotFoundError(f"Media asset not found: {query.media_id!r}.")

        try:
            storage_object = await self._storage_port.get_object(
                media_asset.storage_path
            )
        except ObjectNotFoundError as error:
            raise MediaNotFoundError(
                f"Media storage object not found for asset: {query.media_id!r}."
            ) from error

        return GetMediaResult(
            media_id=media_asset.id,
            storage_path=media_asset.storage_path,
            filename=media_asset.filename,
            mime_type=media_asset.mime_type,
            size=media_asset.size,
            width=media_asset.width,
            height=media_asset.height,
            checksum=media_asset.checksum,
            metadata=media_asset.metadata,
            alt_text=media_asset.alt_text,
            created_at=media_asset.created_at,
            updated_at=media_asset.updated_at,
            storage_object=storage_object,
        )
