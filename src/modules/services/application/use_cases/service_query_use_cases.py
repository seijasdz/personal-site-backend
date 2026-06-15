from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.services.application.dto.service_results import (
    ServiceListResult,
    ServiceResult,
)
from modules.services.application.exceptions.service_application_errors import (
    ServiceNotFoundError,
)
from modules.services.application.mappers.service_application_mapper import (
    ServiceApplicationMapper,
)
from modules.services.application.queries.service_queries import (
    GetServiceBySlugQuery,
    GetServiceQuery,
    ListServicesQuery,
)
from modules.services.domain.repositories.service_repository import ServiceRepository

RepositoryFactory = Callable[[object], ServiceRepository]


class GetServiceUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetServiceQuery) -> ServiceResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            service = await repository.get_by_id(query.service_id)

        if service is None:
            raise ServiceNotFoundError(f"Service not found: {query.service_id!r}.")

        return ServiceApplicationMapper.to_service_result(service)


class GetServiceBySlugUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetServiceBySlugQuery) -> ServiceResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            service = await repository.get_by_slug(query.slug)

        if service is None:
            raise ServiceNotFoundError(f"Service not found: {query.slug!r}.")

        return ServiceApplicationMapper.to_service_result(service)


class ListServicesUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: ListServicesQuery) -> ServiceListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            paginated = await repository.list_services(page_request)

        return ServiceApplicationMapper.to_list_result(
            items=paginated.items,
            page=paginated.page,
            page_size=paginated.page_size,
            total=paginated.total,
            pages=paginated.pages,
        )
