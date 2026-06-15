from __future__ import annotations

from collections.abc import Callable
from types import TracebackType
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from core.database.unit_of_work import UnitOfWork
from modules.services.domain.entities.service import Service
from modules.services.domain.repositories.service_repository import ServiceRepository


class FakeServiceRepository(ServiceRepository):
    def __init__(
        self,
        *,
        services: dict[UUID, Service] | None = None,
        fail_save: bool = False,
    ) -> None:
        self.fail_save = fail_save
        self.saved: dict[UUID, Service] = dict(services or {})
        self.deleted_ids: list[UUID] = []

    async def get_by_id(self, service_id: UUID) -> Service | None:
        return self.saved.get(service_id)

    async def get_by_slug(self, slug: str) -> Service | None:
        for service in self.saved.values():
            if service.slug == slug:
                return service
        return None

    async def list_services(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[Service]:
        items = sorted(
            self.saved.values(),
            key=lambda item: (item.display_order, item.title),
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

    async def save(self, service: Service) -> None:
        if self.fail_save:
            raise RuntimeError("Repository save failed.")
        for existing in self.saved.values():
            if existing.id != service.id and existing.slug == service.slug:
                from modules.services.domain.exceptions.service_errors import (
                    DuplicateServiceSlugError,
                )

                raise DuplicateServiceSlugError("duplicate slug")
        self.saved[service.id] = service

    async def delete(self, service_id: UUID) -> None:
        self.deleted_ids.append(service_id)
        self.saved.pop(service_id, None)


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


def fake_repository_factory(
    repository: FakeServiceRepository,
) -> Callable[[object], ServiceRepository]:
    def factory(_: object) -> ServiceRepository:
        return repository

    return factory


def fake_unit_of_work_factory(
    unit_of_work: FakeUnitOfWork,
) -> Callable[[], FakeUnitOfWork]:
    def factory() -> FakeUnitOfWork:
        return unit_of_work

    return factory
