from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.certifications.application.dto.public_certification_results import (
    PublicCertificationListResult,
)
from modules.certifications.application.mappers.public_certification_application_mapper import (  # noqa: E501
    PublicCertificationApplicationMapper,
)
from modules.certifications.application.queries.public_certification_queries import (
    ListPublicCertificationsQuery,
)
from modules.certifications.domain.repositories.public_certification_read_repository import (  # noqa: E501
    PublicCertificationReadRepository,
)

RepositoryFactory = Callable[[object], PublicCertificationReadRepository]


class ListPublicCertificationsUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(
        self,
        query: ListPublicCertificationsQuery,
    ) -> PublicCertificationListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        filters = PublicCertificationApplicationMapper.to_list_filters(
            featured=query.featured
        )
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_certifications(page_request, filters)
            return PublicCertificationApplicationMapper.to_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )
