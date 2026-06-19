from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.experience.application.dto.public_experience_results import (
    PublicExperienceListResult,
)
from modules.experience.application.mappers.public_experience_application_mapper import (
    PublicExperienceApplicationMapper,
)
from modules.experience.application.queries.public_experience_queries import (
    ListPublicExperiencesQuery,
)
from modules.experience.domain.repositories.public_experience_read_repository import (
    PublicExperienceReadRepository,
)

RepositoryFactory = Callable[[object], PublicExperienceReadRepository]


class ListPublicExperiencesUseCase:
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
        query: ListPublicExperiencesQuery,
    ) -> PublicExperienceListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_entries(page_request)
            return PublicExperienceApplicationMapper.to_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )
