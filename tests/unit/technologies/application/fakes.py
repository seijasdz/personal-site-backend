from __future__ import annotations

from collections.abc import Callable
from types import TracebackType
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from core.database.unit_of_work import UnitOfWork
from core.events.domain_event import DomainEvent
from core.events.event_dispatcher import EventDispatcher, EventHandler
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.domain.entities.technology import Technology
from modules.technologies.domain.repositories.technology_repository import (
    TechnologyRepository,
)


class FakeTechnologyRepository(TechnologyRepository):
    def __init__(
        self,
        *,
        technologies: dict[UUID, Technology] | None = None,
        fail_save: bool = False,
    ) -> None:
        self.fail_save = fail_save
        self.saved: dict[UUID, Technology] = dict(technologies or {})

    async def get_by_id(self, technology_id: UUID) -> Technology | None:
        technology = self.saved.get(technology_id)
        if technology is None or technology.is_deleted:
            return None
        return technology

    async def get_by_slug(self, slug: str) -> Technology | None:
        for technology in self.saved.values():
            if technology.slug == slug and not technology.is_deleted:
                return technology
        return None

    async def list_active(
        self, page_request: PageRequest
    ) -> PaginatedResult[Technology]:
        items = sorted(
            [item for item in self.saved.values() if not item.is_deleted],
            key=lambda item: item.name,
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

    async def save(self, technology: Technology) -> None:
        if self.fail_save:
            raise RuntimeError("Repository save failed.")
        for existing in self.saved.values():
            if existing.id != technology.id and existing.slug == technology.slug:
                from modules.technologies.domain.exceptions.technology_errors import (
                    DuplicateTechnologySlugError,
                )

                raise DuplicateTechnologySlugError("duplicate slug")
            if existing.id != technology.id and existing.name == technology.name:
                from modules.technologies.domain.exceptions.technology_errors import (
                    DuplicateTechnologyNameError,
                )

                raise DuplicateTechnologyNameError("duplicate name")
        self.saved[technology.id] = technology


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
    repository: FakeTechnologyRepository,
) -> Callable[[object], TechnologyRepository]:
    def factory(_: object) -> TechnologyRepository:
        return repository

    return factory


def fake_unit_of_work_factory(
    unit_of_work: FakeUnitOfWork,
) -> Callable[[], FakeUnitOfWork]:
    def factory() -> FakeUnitOfWork:
        return unit_of_work

    return factory
