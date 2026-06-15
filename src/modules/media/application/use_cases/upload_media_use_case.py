from __future__ import annotations

from collections.abc import Callable

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.unit_of_work import UnitOfWork
from core.events.event_dispatcher import EventDispatcher
from core.security.clock import Clock, SystemClock
from core.storage.exceptions import StorageError
from core.storage.storage_port import StoragePort
from core.uuid7 import uuid7
from modules.media.application.checksum import compute_media_checksum
from modules.media.application.commands.upload_media_command import UploadMediaCommand
from modules.media.application.dto.upload_media_result import UploadMediaResult
from modules.media.application.exceptions.media_application_errors import (
    DuplicateMediaError,
    MediaUploadError,
)
from modules.media.application.storage_path import build_media_storage_path
from modules.media.domain.entities.media_asset import MediaAsset
from modules.media.domain.events.media_uploaded_event import MediaUploadedEvent
from modules.media.domain.repositories.media_asset_repository import (
    MediaAssetRepository,
)
from modules.media.infrastructure.repositories.sqlalchemy_media_asset_repository import (  # noqa: E501
    SqlAlchemyMediaAssetRepository,
)


class UploadMediaUseCase:
    def __init__(
        self,
        *,
        storage_port: StoragePort,
        unit_of_work_factory: Callable[[], UnitOfWork],
        event_dispatcher: EventDispatcher,
        repository_factory: Callable[
            [AsyncSession],
            MediaAssetRepository,
        ] = SqlAlchemyMediaAssetRepository,
        clock: Clock | None = None,
    ) -> None:
        self._storage_port = storage_port
        self._unit_of_work_factory = unit_of_work_factory
        self._event_dispatcher = event_dispatcher
        self._repository_factory = repository_factory
        self._clock = clock or SystemClock()

    async def execute(self, command: UploadMediaCommand) -> UploadMediaResult:
        self._validate_command(command)

        checksum = compute_media_checksum(command.content)
        media_id = uuid7()
        storage_path = build_media_storage_path(media_id, command.filename)
        storage_uploaded = False

        try:
            await self._storage_port.put_object(
                storage_path,
                command.content,
                command.mime_type,
            )
            storage_uploaded = True

            now = self._clock.now()
            media_asset = MediaAsset.create(
                id=media_id,
                storage_path=storage_path,
                filename=command.filename.strip(),
                mime_type=command.mime_type.strip(),
                size=len(command.content),
                width=command.width,
                height=command.height,
                checksum=checksum,
                metadata=command.metadata,
                alt_text=command.alt_text,
                created_at=now,
            )

            async with self._unit_of_work_factory() as unit_of_work:
                repository = self._repository_factory(unit_of_work.session)
                await repository.save(media_asset)
                await unit_of_work.commit()

            await self._event_dispatcher.dispatch(
                MediaUploadedEvent(
                    media_asset_id=media_asset.id,
                    storage_path=media_asset.storage_path,
                    checksum=media_asset.checksum,
                )
            )

            return UploadMediaResult(
                media_id=media_asset.id,
                storage_path=media_asset.storage_path,
                filename=media_asset.filename,
                mime_type=media_asset.mime_type,
                size=media_asset.size,
                checksum=media_asset.checksum,
                created_at=media_asset.created_at,
            )
        except DuplicateMediaError:
            await self._compensate_storage_upload(storage_path, storage_uploaded)
            raise
        except IntegrityError as error:
            await self._compensate_storage_upload(storage_path, storage_uploaded)
            raise DuplicateMediaError(
                "Media asset with the same checksum already exists."
            ) from error
        except StorageError:
            raise
        except MediaUploadError:
            raise
        except Exception as error:
            await self._compensate_storage_upload(storage_path, storage_uploaded)
            raise MediaUploadError("Media upload failed during persistence.") from error

    async def _compensate_storage_upload(
        self,
        storage_path: str,
        storage_uploaded: bool,
    ) -> None:
        if not storage_uploaded:
            return
        try:
            await self._storage_port.delete_object(storage_path)
        except StorageError as error:
            raise MediaUploadError(
                "Media upload failed and storage compensation could not complete."
            ) from error

    def _validate_command(self, command: UploadMediaCommand) -> None:
        if not command.content:
            raise MediaUploadError("Upload content must not be empty.")
        if not command.filename.strip():
            raise MediaUploadError("Upload filename must not be empty.")
        if not command.mime_type.strip():
            raise MediaUploadError("Upload mime type must not be empty.")
