from __future__ import annotations

from collections.abc import Callable

from core.database.pagination import PageRequest
from core.database.unit_of_work import UnitOfWork
from modules.media.application.dto.media_asset_list_results import MediaAssetListResult
from modules.media.application.mappers.media_application_mapper import (
    MediaApplicationMapper,
)
from modules.media.application.queries.list_media_assets_query import (
    ListMediaAssetsQuery,
)
from modules.media.domain.repositories.media_asset_repository import (
    MediaAssetRepository,
)

RepositoryFactory = Callable[[object], MediaAssetRepository]


class ListMediaAssetsUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory

    async def execute(self, query: ListMediaAssetsQuery) -> MediaAssetListResult:
        page_request = PageRequest(page=query.page, page_size=query.page_size)
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            page = await repository.list_media_assets(page_request)
            return MediaApplicationMapper.to_list_result(
                items=page.items,
                page=page.page,
                page_size=page.page_size,
                total=page.total,
            )
