from collections.abc import Callable
from datetime import UTC, datetime

import pytest

from core.database.pagination import PageRequest, PaginatedResult
from core.uuid7 import uuid7
from modules.technologies.application.exceptions.technology_application_errors import (
    TechnologyNotFoundError,
)
from modules.technologies.application.queries.public_technology_queries import (
    GetPublicTechnologyBySlugQuery,
    ListPublicTechnologiesQuery,
)
from modules.technologies.application.use_cases.public_technology_use_cases import (
    GetPublicTechnologyBySlugUseCase,
    ListPublicTechnologiesUseCase,
)
from modules.technologies.domain.read_models.public_technology_read_models import (
    PublicTechnologyDetailReadModel,
    PublicTechnologyListItemReadModel,
)
from modules.technologies.domain.repositories.public_technology_read_repository import (
    PublicTechnologyReadRepository,
)
from shared.domain.enums.technology_category import TechnologyCategory


class FakeUnitOfWork:
    def __init__(self, session: object) -> None:
        self.session = session

    async def __aenter__(self) -> "FakeUnitOfWork":
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        return None

    async def commit(self) -> None:
        return None


class FakePublicTechnologyReadRepository(PublicTechnologyReadRepository):
    def __init__(
        self,
        *,
        by_slug: dict[str, PublicTechnologyDetailReadModel] | None = None,
        list_items: list[PublicTechnologyListItemReadModel] | None = None,
    ) -> None:
        self.by_slug = by_slug or {}
        self.list_items = list_items or []
        self.last_page_request: PageRequest | None = None

    async def get_by_slug(self, slug: str) -> PublicTechnologyDetailReadModel | None:
        return self.by_slug.get(slug)

    async def list_technologies(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[PublicTechnologyListItemReadModel]:
        self.last_page_request = page_request
        return PaginatedResult(
            items=self.list_items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=len(self.list_items),
        )


def fake_public_read_repository_factory(
    repository: FakePublicTechnologyReadRepository,
) -> Callable[[object], PublicTechnologyReadRepository]:
    def factory(_: object) -> PublicTechnologyReadRepository:
        return repository

    return factory


def _list_item(*, slug: str = "python") -> PublicTechnologyListItemReadModel:
    technology_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    return PublicTechnologyListItemReadModel(
        id=technology_id,
        name="Python",
        slug=slug,
        category=TechnologyCategory.LANGUAGE,
        icon_media_id=None,
        created_at=created_at,
        updated_at=created_at,
    )


def _detail(*, slug: str = "python") -> PublicTechnologyDetailReadModel:
    technology_id = uuid7()
    created_at = datetime(2026, 1, 1, tzinfo=UTC)
    return PublicTechnologyDetailReadModel(
        id=technology_id,
        name="Python",
        slug=slug,
        description="Python language",
        website="https://python.org",
        category=TechnologyCategory.LANGUAGE,
        icon_media_id=None,
        created_at=created_at,
        updated_at=created_at,
    )


@pytest.mark.asyncio
async def test_list_public_technologies_returns_mapped_results() -> None:
    list_item = _list_item()
    repository = FakePublicTechnologyReadRepository(list_items=[list_item])
    use_case = ListPublicTechnologiesUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=fake_public_read_repository_factory(repository),
    )

    result = await use_case.execute(ListPublicTechnologiesQuery(page=1, page_size=20))

    assert result.total == 1
    assert len(result.items) == 1
    assert result.items[0].slug == list_item.slug
    assert result.items[0].name == list_item.name
    assert result.page == 1
    assert result.page_size == 20
    assert result.pages == 1
    assert repository.last_page_request is not None
    assert repository.last_page_request.page == 1
    assert repository.last_page_request.page_size == 20


@pytest.mark.asyncio
async def test_get_public_technology_by_slug_raises_not_found() -> None:
    repository = FakePublicTechnologyReadRepository()
    use_case = GetPublicTechnologyBySlugUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=fake_public_read_repository_factory(repository),
    )

    with pytest.raises(TechnologyNotFoundError, match="missing-tech"):
        await use_case.execute(GetPublicTechnologyBySlugQuery(slug="missing-tech"))


@pytest.mark.asyncio
async def test_get_public_technology_by_slug_returns_result() -> None:
    detail = _detail(slug="python")
    repository = FakePublicTechnologyReadRepository(by_slug={"python": detail})
    use_case = GetPublicTechnologyBySlugUseCase(
        unit_of_work_factory=lambda: FakeUnitOfWork(repository),
        repository_factory=fake_public_read_repository_factory(repository),
    )

    result = await use_case.execute(GetPublicTechnologyBySlugQuery(slug="python"))

    assert result.id == detail.id
    assert result.slug == "python"
    assert result.description == detail.description
    assert result.website == detail.website
