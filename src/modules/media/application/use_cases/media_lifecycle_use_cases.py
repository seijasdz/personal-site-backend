from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from modules.media.application.commands.media_lifecycle_commands import (
    ArchiveMediaCommand,
    PublishMediaCommand,
)
from modules.media.application.dto.media_asset_result import MediaAssetResult
from modules.media.application.exceptions.media_application_errors import (
    InvalidMediaOperationError,
    MediaNotFoundError,
)
from modules.media.application.mappers.media_application_mapper import (
    MediaApplicationMapper,
)
from modules.media.domain.exceptions.media_errors import (
    InvalidMediaAssetError,
    MediaAssetAlreadyDeletedError,
)
from modules.media.domain.repositories.media_asset_repository import (
    MediaAssetRepository,
)

RepositoryFactory = Callable[[object], MediaAssetRepository]


class PublishMediaUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._clock = clock or SystemClock()

    async def execute(self, command: PublishMediaCommand) -> MediaAssetResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            media_asset = await repository.get_by_id(command.media_id)
            if media_asset is None:
                raise MediaNotFoundError(
                    f"Media asset not found: {command.media_id!r}."
                )

            now = self._clock.now()
            try:
                media_asset.publish(updated_at=now)
            except (InvalidMediaAssetError, MediaAssetAlreadyDeletedError) as error:
                raise InvalidMediaOperationError(str(error)) from error

            await repository.save(media_asset)
            await unit_of_work.commit()

        return MediaApplicationMapper.to_media_asset_result(media_asset)


class ArchiveMediaUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._clock = clock or SystemClock()

    async def execute(self, command: ArchiveMediaCommand) -> MediaAssetResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            media_asset = await repository.get_by_id(command.media_id)
            if media_asset is None:
                raise MediaNotFoundError(
                    f"Media asset not found: {command.media_id!r}."
                )

            now = self._clock.now()
            try:
                media_asset.archive(updated_at=now)
            except (InvalidMediaAssetError, MediaAssetAlreadyDeletedError) as error:
                raise InvalidMediaOperationError(str(error)) from error

            await repository.save(media_asset)
            await unit_of_work.commit()

        return MediaApplicationMapper.to_media_asset_result(media_asset)
