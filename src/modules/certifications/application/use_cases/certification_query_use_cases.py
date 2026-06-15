from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.certifications.application.dto.certification_results import (
    CertificationListResult,
    CertificationResult,
)
from modules.certifications.application.exceptions.certification_application_errors import (  # noqa: E501
    CertificationNotFoundError,
)
from modules.certifications.application.mappers.certification_application_mapper import (  # noqa: E501
    CertificationApplicationMapper,
)
from modules.certifications.application.queries.certification_queries import (
    GetCertificationBySlugQuery,
    GetCertificationQuery,
    ListCertificationsQuery,
)
from modules.certifications.domain.repositories.certification_repository import (
    CertificationRepository,
)

RepositoryFactory = Callable[[object], CertificationRepository]


class GetCertificationUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetCertificationQuery) -> CertificationResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            certification = await repository.get_by_id(query.certification_id)

        if certification is None:
            raise CertificationNotFoundError(
                f"Certification not found: {query.certification_id!r}."
            )

        return CertificationApplicationMapper.to_certification_result(certification)


class GetCertificationBySlugUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: GetCertificationBySlugQuery) -> CertificationResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            certification = await repository.get_by_slug(query.slug)

        if certification is None:
            raise CertificationNotFoundError(
                f"Certification not found: {query.slug!r}."
            )

        return CertificationApplicationMapper.to_certification_result(certification)


class ListCertificationsUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: ListCertificationsQuery) -> CertificationListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            paginated = await repository.list_certifications(page_request)

        return CertificationApplicationMapper.to_list_result(
            items=paginated.items,
            page=paginated.page,
            page_size=paginated.page_size,
            total=paginated.total,
            pages=paginated.pages,
        )
