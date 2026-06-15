from datetime import UTC, datetime
from uuid import uuid4

import pytest
from tests.unit.blog.application.fakes import (
    FakeBlogTagRepository,
    FakeUnitOfWork,
    fake_tag_repository_factory,
    fake_unit_of_work_factory,
)
from tests.unit.blog.conftest import BlogTagFactory

from core.security.clock import Clock
from modules.blog.application.commands.blog_tag_commands import (
    CreateBlogTagCommand,
    DeleteBlogTagCommand,
    UpdateBlogTagCommand,
)
from modules.blog.application.exceptions.blog_application_errors import (
    BlogTagNotFoundError,
)
from modules.blog.application.queries.blog_tag_queries import (
    GetBlogTagQuery,
    ListBlogTagsQuery,
)
from modules.blog.application.use_cases.blog_tag_query_use_cases import (
    GetBlogTagUseCase,
    ListBlogTagsUseCase,
)
from modules.blog.application.use_cases.create_blog_tag_use_case import (
    CreateBlogTagUseCase,
)
from modules.blog.application.use_cases.delete_blog_tag_use_case import (
    DeleteBlogTagUseCase,
)
from modules.blog.application.use_cases.update_blog_tag_use_case import (
    UpdateBlogTagUseCase,
)
from shared.domain.exceptions.slug_errors import InvalidSlugError


class FixedClock(Clock):
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


@pytest.fixture
def fixed_clock() -> FixedClock:
    return FixedClock(datetime(2026, 1, 1, tzinfo=UTC))


@pytest.mark.asyncio
async def test_create_blog_tag_persists_tag(fixed_clock: FixedClock) -> None:
    repository = FakeBlogTagRepository()
    use_case = CreateBlogTagUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_tag_repository_factory(repository),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        CreateBlogTagCommand(name="Python", actor_id=uuid4(), slug="python")
    )

    assert result.slug == "python"
    assert len(repository.saved) == 1


@pytest.mark.asyncio
async def test_create_blog_tag_rejects_empty_name(fixed_clock: FixedClock) -> None:
    use_case = CreateBlogTagUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_tag_repository_factory(FakeBlogTagRepository()),
        clock=fixed_clock,
    )

    with pytest.raises(InvalidSlugError):
        await use_case.execute(CreateBlogTagCommand(name="   ", actor_id=uuid4()))


@pytest.mark.asyncio
async def test_update_blog_tag_updates_fields(fixed_clock: FixedClock) -> None:
    tag = BlogTagFactory.create()
    repository = FakeBlogTagRepository(tags={tag.id: tag})
    use_case = UpdateBlogTagUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_tag_repository_factory(repository),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        UpdateBlogTagCommand(
            tag_id=tag.id,
            name="FastAPI",
            actor_id=uuid4(),
            slug="fastapi",
        )
    )

    assert result.name == "FastAPI"
    assert repository.saved[tag.id].slug == "fastapi"


@pytest.mark.asyncio
async def test_update_blog_tag_raises_not_found(fixed_clock: FixedClock) -> None:
    use_case = UpdateBlogTagUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_tag_repository_factory(FakeBlogTagRepository()),
        clock=fixed_clock,
    )

    with pytest.raises(BlogTagNotFoundError):
        await use_case.execute(
            UpdateBlogTagCommand(tag_id=uuid4(), name="Python", actor_id=uuid4())
        )


@pytest.mark.asyncio
async def test_delete_blog_tag_removes_tag() -> None:
    tag = BlogTagFactory.create()
    repository = FakeBlogTagRepository(tags={tag.id: tag})
    use_case = DeleteBlogTagUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_tag_repository_factory(repository),
    )

    await use_case.execute(DeleteBlogTagCommand(tag_id=tag.id, actor_id=uuid4()))

    assert tag.id not in repository.saved


@pytest.mark.asyncio
async def test_get_blog_tag_returns_result() -> None:
    tag = BlogTagFactory.create()
    repository = FakeBlogTagRepository(tags={tag.id: tag})
    use_case = GetBlogTagUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_tag_repository_factory(repository),
    )

    result = await use_case.execute(GetBlogTagQuery(tag_id=tag.id))

    assert result.slug == tag.slug


@pytest.mark.asyncio
async def test_list_blog_tags_returns_paginated_results() -> None:
    tag = BlogTagFactory.create()
    repository = FakeBlogTagRepository(tags={tag.id: tag})
    use_case = ListBlogTagsUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_tag_repository_factory(repository),
    )

    result = await use_case.execute(ListBlogTagsQuery(page=1, page_size=20))

    assert result.total == 1
    assert result.items[0].slug == tag.slug
