from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from types import TracebackType
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from core.database.unit_of_work import UnitOfWork
from core.events.domain_event import DomainEvent
from core.events.event_dispatcher import EventDispatcher, EventHandler
from core.storage.exceptions import ObjectNotFoundError, StorageOperationError
from core.storage.storage_object import StorageObject
from core.storage.storage_port import StoragePort
from modules.media.domain.entities.media_asset import MediaAsset
from modules.media.domain.exceptions.media_errors import DuplicateMediaChecksumError
from modules.media.domain.repositories.media_asset_repository import (
    MediaAssetRepository,
)
from shared.domain.enums.publication_status import PublicationStatus


class FakeStoragePort(StoragePort):
    def __init__(
        self,
        *,
        fail_put: bool = False,
        fail_delete: bool = False,
    ) -> None:
        self.fail_put = fail_put
        self.fail_delete = fail_delete
        self.objects: dict[str, bytes] = {}
        self.content_types: dict[str, str] = {}
        self.delete_calls: list[str] = []

    async def put_object(
        self,
        storage_path: str,
        content: bytes,
        content_type: str,
    ) -> None:
        if self.fail_put:
            raise StorageOperationError("Storage put failed.")
        self.objects[storage_path] = content
        self.content_types[storage_path] = content_type

    async def get_object(self, storage_path: str) -> StorageObject:
        if storage_path not in self.objects:
            raise ObjectNotFoundError(storage_path)
        content = self.objects[storage_path]

        async def stream() -> AsyncIterator[bytes]:
            yield content

        return StorageObject(
            content=stream(),
            content_type=self.content_types.get(
                storage_path, "application/octet-stream"
            ),
            content_length=len(content),
        )

    async def delete_object(self, storage_path: str) -> None:
        if self.fail_delete:
            raise StorageOperationError("Storage delete failed.")
        self.delete_calls.append(storage_path)
        self.objects.pop(storage_path, None)

    async def exists(self, storage_path: str) -> bool:
        return storage_path in self.objects


class FakeMediaAssetRepository(MediaAssetRepository):
    def __init__(
        self,
        *,
        fail_save: bool = False,
        duplicate_checksums: set[str] | None = None,
    ) -> None:
        self.fail_save = fail_save
        self.duplicate_checksums = duplicate_checksums or set()
        self.saved_assets: dict[UUID, MediaAsset] = {}

    async def get_by_id(self, media_id: UUID) -> MediaAsset | None:
        asset = self.saved_assets.get(media_id)
        if asset is None or asset.is_deleted:
            return None
        return asset

    async def get_published_by_id(self, media_id: UUID) -> MediaAsset | None:
        asset = await self.get_by_id(media_id)
        if asset is None or not asset.is_publicly_available:
            return None
        return asset

    async def list_media_assets(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[MediaAsset]:
        assets = [
            asset
            for asset in self.saved_assets.values()
            if not asset.is_deleted
        ]
        assets.sort(key=lambda item: (-item.created_at.timestamp(), item.filename))
        total = len(assets)
        start = page_request.offset
        end = start + page_request.limit
        page_items = assets[start:end]
        return PaginatedResult(
            items=page_items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=total,
        )

    async def save(self, media_asset: MediaAsset) -> None:
        if self.fail_save:
            raise RuntimeError("Repository save failed.")
        if media_asset.checksum in self.duplicate_checksums:
            raise DuplicateMediaChecksumError(
                "Media asset with the same checksum already exists."
            )
        self.duplicate_checksums.add(media_asset.checksum)
        self.saved_assets[media_asset.id] = media_asset


class FakeUnitOfWork(UnitOfWork):
    def __init__(self, *, fail_commit: bool = False) -> None:
        self.fail_commit = fail_commit
        self.committed = False
        self.rolled_back = False
        self._session = object()

    @property
    def session(self) -> AsyncSession:
        return self._session  # type: ignore[return-value]

    async def commit(self) -> None:
        if self.fail_commit:
            raise RuntimeError("Unit of work commit failed.")
        self.committed = True

    async def rollback(self) -> None:
        self.rolled_back = True

    async def __aenter__(self) -> FakeUnitOfWork:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if exc_type is not None:
            await self.rollback()


class FakeMediaPublicationPort:
    def __init__(self) -> None:
        self.published_media_ids: list[UUID | None] = []

    async def publish_referenced_media_in_session(
        self,
        session: object,
        media_id: UUID | None,
    ) -> None:
        _ = session
        if media_id is not None:
            self.published_media_ids.append(media_id)


class FakeEventDispatcher(EventDispatcher):
    def __init__(self) -> None:
        self.dispatched_events: list[DomainEvent] = []

    def register(
        self,
        event_type: type[DomainEvent],
        handler: EventHandler,
    ) -> None:
        return None

    async def dispatch(self, event: DomainEvent) -> None:
        self.dispatched_events.append(event)


def fake_repository_factory(
    repository: FakeMediaAssetRepository,
) -> Callable[[object], MediaAssetRepository]:
    def factory(_: object) -> MediaAssetRepository:
        return repository

    return factory


def fake_unit_of_work_factory(
    unit_of_work: FakeUnitOfWork,
) -> Callable[[], FakeUnitOfWork]:
    def factory() -> FakeUnitOfWork:
        return unit_of_work

    return factory
