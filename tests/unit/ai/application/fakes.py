from __future__ import annotations

from collections.abc import Callable
from types import TracebackType
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from core.database.unit_of_work import UnitOfWork
from core.events.domain_event import DomainEvent
from core.events.event_dispatcher import EventDispatcher
from modules.ai.domain.entities.ai_showcase_entry import AiShowcaseEntry
from modules.ai.domain.exceptions.ai_showcase_errors import (
    DuplicateAiShowcaseEntrySlugError,
)
from modules.ai.domain.repositories.ai_showcase_entry_repository import (
    AiShowcaseEntryRepository,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)


class FakeAiShowcaseEntryRepository(AiShowcaseEntryRepository):
    def __init__(
        self,
        *,
        entries: dict[UUID, AiShowcaseEntry] | None = None,
        fail_save: bool = False,
    ) -> None:
        self.fail_save = fail_save
        self.saved: dict[UUID, AiShowcaseEntry] = dict(entries or {})

    async def get_by_id(self, ai_showcase_entry_id: UUID) -> AiShowcaseEntry | None:
        entry = self.saved.get(ai_showcase_entry_id)
        if entry is None or entry.is_deleted:
            return None
        return entry

    async def get_by_slug(self, slug: str) -> AiShowcaseEntry | None:
        for entry in self.saved.values():
            if entry.slug == slug and not entry.is_deleted:
                return entry
        return None

    async def exists(self, ai_showcase_entry_id: UUID) -> bool:
        entry = self.saved.get(ai_showcase_entry_id)
        return entry is not None and not entry.is_deleted

    async def list_ai_showcase_entries(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[AiShowcaseEntry]:
        items = sorted(
            [entry for entry in self.saved.values() if not entry.is_deleted],
            key=lambda item: (item.created_at, item.title),
            reverse=True,
        )
        start = page_request.offset
        end = start + page_request.limit
        page_items = items[start:end]
        return PaginatedResult(
            items=page_items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=len(items),
        )

    async def save(self, ai_showcase_entry: AiShowcaseEntry) -> None:
        if self.fail_save:
            raise RuntimeError("Repository save failed.")
        for existing in self.saved.values():
            if (
                existing.id != ai_showcase_entry.id
                and existing.slug == ai_showcase_entry.slug
            ):
                raise DuplicateAiShowcaseEntrySlugError("duplicate slug")
        self.saved[ai_showcase_entry.id] = ai_showcase_entry


class FakeUnitOfWork(UnitOfWork):
    def __init__(self, *, fail_commit: bool = False) -> None:
        self.fail_commit = fail_commit
        self.committed = False
        self._session = object()

    @property
    def session(self) -> AsyncSession:
        return self._session  # type: ignore[return-value]

    async def commit(self) -> None:
        if self.fail_commit:
            raise RuntimeError("Unit of work commit failed.")
        self.committed = True

    async def rollback(self) -> None:
        return None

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


class FakeMediaAssetExistencePort(MediaAssetExistencePort):
    def __init__(self, existing_ids: set[UUID] | None = None) -> None:
        self.existing_ids = existing_ids or set()

    async def exists(self, media_asset_id: UUID) -> bool:
        return media_asset_id in self.existing_ids


class FakeTechnologyExistencePort(TechnologyExistencePort):
    def __init__(self, existing_ids: set[UUID] | None = None) -> None:
        self.existing_ids = existing_ids or set()

    async def exists(self, technology_id: UUID) -> bool:
        return technology_id in self.existing_ids


class FakeEventDispatcher(EventDispatcher):
    def __init__(self) -> None:
        self.events: list[DomainEvent] = []

    def register(self, event_type, handler) -> None:
        _ = (event_type, handler)

    async def dispatch(self, event: DomainEvent) -> None:
        self.events.append(event)


def fake_entry_repository_factory(
    repository: FakeAiShowcaseEntryRepository,
) -> Callable[[object], AiShowcaseEntryRepository]:
    def factory(_: object) -> AiShowcaseEntryRepository:
        return repository

    return factory


def fake_unit_of_work_factory(
    unit_of_work: FakeUnitOfWork,
) -> Callable[[], FakeUnitOfWork]:
    def factory() -> FakeUnitOfWork:
        return unit_of_work

    return factory
