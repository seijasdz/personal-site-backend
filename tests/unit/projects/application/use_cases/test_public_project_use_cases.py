from collections.abc import Callable
from datetime import UTC, datetime

import pytest
from tests.unit.projects.application.fakes import (
    FakeUnitOfWork,
    fake_unit_of_work_factory,
)

from core.database.pagination import PageRequest, PaginatedResult
from core.uuid7 import uuid7
from modules.projects.application.exceptions.project_application_errors import (
    ProjectNotFoundError,
)
from modules.projects.application.queries.public_project_queries import (
    GetPublicProjectBySlugQuery,
    ListPublicProjectsQuery,
)
from modules.projects.application.use_cases.public_project_use_cases import (
    GetPublicProjectBySlugUseCase,
    ListPublicProjectsUseCase,
)
from modules.projects.domain.read_models.public_project_read_models import (
    PublicProjectDetailReadModel,
    PublicProjectListFilters,
    PublicProjectListItemReadModel,
)
from modules.projects.domain.repositories.public_project_read_repository import (
    PublicProjectReadRepository,
)
from shared.domain.enums.project_type import ProjectType
from shared.value_objects.seo_meta import SeoMeta


class FakePublicProjectReadRepository(PublicProjectReadRepository):
    def __init__(
        self,
        *,
        published_by_slug: dict[str, PublicProjectDetailReadModel] | None = None,
        list_items: list[PublicProjectListItemReadModel] | None = None,
    ) -> None:
        self.published_by_slug = published_by_slug or {}
        self.list_items = list_items or []
        self.last_list_filters: PublicProjectListFilters | None = None
        self.last_page_request: PageRequest | None = None

    async def get_published_by_slug(
        self,
        slug: str,
    ) -> PublicProjectDetailReadModel | None:
        return self.published_by_slug.get(slug)

    async def list_published(
        self,
        page_request: PageRequest,
        filters: PublicProjectListFilters,
    ) -> PaginatedResult[PublicProjectListItemReadModel]:
        self.last_page_request = page_request
        self.last_list_filters = filters
        return PaginatedResult(
            items=self.list_items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=len(self.list_items),
        )


def fake_public_read_repository_factory(
    repository: FakePublicProjectReadRepository,
) -> Callable[[object], PublicProjectReadRepository]:
    def factory(_: object) -> PublicProjectReadRepository:
        return repository

    return factory


def _list_item(
    *,
    slug: str = "portfolio-platform",
) -> PublicProjectListItemReadModel:
    project_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    return PublicProjectListItemReadModel(
        id=project_id,
        title="Portfolio Platform",
        slug=slug,
        summary="Summary",
        project_type=ProjectType.PROFESSIONAL,
        is_featured=False,
        cover_media_id=None,
        created_at=created_at,
        updated_at=created_at,
    )


def _detail(
    *,
    slug: str = "portfolio-platform",
) -> PublicProjectDetailReadModel:
    project_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    return PublicProjectDetailReadModel(
        id=project_id,
        title="Portfolio Platform",
        slug=slug,
        summary="Summary",
        description="Description",
        project_type=ProjectType.PROFESSIONAL,
        is_featured=False,
        publish_at=None,
        seo_meta=SeoMeta(),
        cover_media_id=None,
        links=[],
        metrics=[],
        gallery_media=[],
        snapshot=[],
        challenge=None,
        solution=None,
        outcome=None,
        architecture_notes=None,
        technologies=[],
        created_at=created_at,
        updated_at=created_at,
    )


@pytest.mark.asyncio
async def test_list_public_projects_returns_mapped_results() -> None:
    list_item = _list_item()
    repository = FakePublicProjectReadRepository(list_items=[list_item])
    use_case = ListPublicProjectsUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_public_read_repository_factory(repository),
    )

    result = await use_case.execute(
        ListPublicProjectsQuery(page=1, page_size=20, featured=True)
    )

    assert result.total == 1
    assert len(result.items) == 1
    assert result.items[0].slug == list_item.slug
    assert result.items[0].title == list_item.title
    assert result.page == 1
    assert result.page_size == 20
    assert result.pages == 1
    assert repository.last_list_filters is not None
    assert repository.last_list_filters.featured is True


@pytest.mark.asyncio
async def test_get_public_project_by_slug_raises_not_found() -> None:
    repository = FakePublicProjectReadRepository()
    use_case = GetPublicProjectBySlugUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_public_read_repository_factory(repository),
    )

    with pytest.raises(ProjectNotFoundError, match="missing-project"):
        await use_case.execute(GetPublicProjectBySlugQuery(slug="missing-project"))


@pytest.mark.asyncio
async def test_get_public_project_by_slug_returns_result() -> None:
    detail = _detail(slug="published-project")
    repository = FakePublicProjectReadRepository(
        published_by_slug={"published-project": detail}
    )
    use_case = GetPublicProjectBySlugUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_public_read_repository_factory(repository),
    )

    result = await use_case.execute(GetPublicProjectBySlugQuery(slug="published-project"))

    assert result.id == detail.id
    assert result.slug == "published-project"
    assert result.description == detail.description
