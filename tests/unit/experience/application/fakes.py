from __future__ import annotations

from collections.abc import Callable
from types import TracebackType
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from core.database.unit_of_work import UnitOfWork
from modules.experience.domain.entities.experience_entry import ExperienceEntry
from modules.experience.domain.repositories.experience_entry_repository import (
    ExperienceEntryRepository,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)


class FakeExperienceEntryRepository(ExperienceEntryRepository):
    def __init__(
        self,
        *,
        entries: dict[UUID, ExperienceEntry] | None = None,
        fail_save: bool = False,
    ) -> None:
        self.fail_save = fail_save
        self.saved: dict[UUID, ExperienceEntry] = dict(entries or {})
        self.deleted_ids: list[UUID] = []

    async def get_by_id(self, experience_id: UUID) -> ExperienceEntry | None:
        return self.saved.get(experience_id)

    async def list_entries(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[ExperienceEntry]:
        items = sorted(
            self.saved.values(),
            key=lambda item: (item.display_order, item.start_date),
            reverse=False,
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

    async def save(self, experience_entry: ExperienceEntry) -> None:
        if self.fail_save:
            raise RuntimeError("Repository save failed.")
        self.saved[experience_entry.id] = experience_entry

    async def delete(self, experience_id: UUID) -> None:
        self.deleted_ids.append(experience_id)
        self.saved.pop(experience_id, None)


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


def fake_repository_factory(
    repository: FakeExperienceEntryRepository,
) -> Callable[[object], ExperienceEntryRepository]:
    def factory(_: object) -> ExperienceEntryRepository:
        return repository

    return factory


def fake_unit_of_work_factory(
    unit_of_work: FakeUnitOfWork,
) -> Callable[[], FakeUnitOfWork]:
    def factory() -> FakeUnitOfWork:
        return unit_of_work

    return factory
