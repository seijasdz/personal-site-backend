from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from tests.unit.media.application.fakes import FakeMediaPublicationPort
from tests.unit.blog.application.fakes import (
    FakeBlogCategoryRepository,
    FakeBlogPostRepository,
    FakeBlogTagRepository,
    FakeEventDispatcher,
    FakeMediaAssetExistencePort,
    FakeTechnologyExistencePort,
    FakeUnitOfWork,
    fake_category_repository_factory,
    fake_post_repository_factory,
    fake_tag_repository_factory,
    fake_unit_of_work_factory,
)
from tests.unit.blog.conftest import (
    BlogCategoryFactory,
    BlogPostFactory,
    BlogTagFactory,
)

from core.security.clock import Clock
from modules.blog.application.commands.blog_post_commands import (
    ArchiveBlogPostCommand,
    BlogPostRelatedPostCommand,
    BlogPostTagCommand,
    BlogPostTechnologyCommand,
    CreateBlogPostCommand,
    DeleteBlogPostCommand,
    PublishBlogPostCommand,
    UpdateBlogPostCommand,
)
from modules.blog.application.exceptions.blog_application_errors import (
    BlogPostNotFoundError,
    CategoryReferenceNotFoundError,
    InvalidBlogPostOperationError,
    MediaReferenceNotFoundError,
    RelatedBlogPostReferenceNotFoundError,
    TagReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.blog.application.queries.blog_post_queries import GetBlogPostQuery
from modules.blog.application.use_cases.archive_blog_post_use_case import (
    ArchiveBlogPostUseCase,
)
from modules.blog.application.use_cases.blog_post_query_use_cases import (
    GetBlogPostUseCase,
    ListBlogPostsQuery,
    ListBlogPostsUseCase,
)
from modules.blog.application.use_cases.create_blog_post_use_case import (
    CreateBlogPostUseCase,
)
from modules.blog.application.use_cases.delete_blog_post_use_case import (
    DeleteBlogPostUseCase,
)
from modules.blog.application.use_cases.publish_blog_post_use_case import (
    PublishBlogPostUseCase,
)
from modules.blog.application.use_cases.update_blog_post_use_case import (
    UpdateBlogPostUseCase,
)
from modules.blog.domain.events.blog_events import (
    BlogPostArchivedEvent,
    BlogPostPublishedEvent,
)
from modules.blog.domain.exceptions.blog_errors import DuplicateBlogPostSlugError
from shared.domain.enums.publication_status import PublicationStatus


class FixedClock(Clock):
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


@pytest.fixture
def fixed_clock() -> FixedClock:
    return FixedClock(datetime(2026, 1, 1, tzinfo=UTC))


def _post_use_case_dependencies(
    *,
    post_repository: FakeBlogPostRepository,
    category_repository: FakeBlogCategoryRepository,
    tag_repository: FakeBlogTagRepository,
    fixed_clock: FixedClock,
) -> dict[str, object]:
    return {
        "unit_of_work_factory": fake_unit_of_work_factory(FakeUnitOfWork()),
        "repository_factory": fake_post_repository_factory(post_repository),
        "category_repository_factory": fake_category_repository_factory(
            category_repository
        ),
        "tag_repository_factory": fake_tag_repository_factory(tag_repository),
        "media_asset_existence_port": FakeMediaAssetExistencePort(),
        "technology_existence_port": FakeTechnologyExistencePort(),
        "clock": fixed_clock,
    }


@pytest.mark.asyncio
async def test_create_blog_post_persists_draft(fixed_clock: FixedClock) -> None:
    category = BlogCategoryFactory.create()
    category_repository = FakeBlogCategoryRepository(
        categories={category.id: category}
    )
    post_repository = FakeBlogPostRepository()
    use_case = CreateBlogPostUseCase(
        **_post_use_case_dependencies(
            post_repository=post_repository,
            category_repository=category_repository,
            tag_repository=FakeBlogTagRepository(),
            fixed_clock=fixed_clock,
        )
    )

    result = await use_case.execute(
        CreateBlogPostCommand(
            title="Building APIs",
            excerpt="Excerpt",
            content="Detailed blog post content.",
            category_id=category.id,
            actor_id=uuid4(),
            slug="building-apis",
        )
    )

    assert result.publication_status == PublicationStatus.DRAFT
    assert len(post_repository.saved) == 1
    assert result.reading_time >= 1


@pytest.mark.asyncio
async def test_create_blog_post_rejects_missing_category(fixed_clock: FixedClock) -> None:
    use_case = CreateBlogPostUseCase(
        **_post_use_case_dependencies(
            post_repository=FakeBlogPostRepository(),
            category_repository=FakeBlogCategoryRepository(),
            tag_repository=FakeBlogTagRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(CategoryReferenceNotFoundError):
        await use_case.execute(
            CreateBlogPostCommand(
                title="Building APIs",
                excerpt="Excerpt",
                content="Content",
                category_id=uuid4(),
                actor_id=uuid4(),
            )
        )


@pytest.mark.asyncio
async def test_create_blog_post_rejects_missing_media(fixed_clock: FixedClock) -> None:
    category = BlogCategoryFactory.create()
    category_repository = FakeBlogCategoryRepository(
        categories={category.id: category}
    )
    media_id = uuid4()
    use_case = CreateBlogPostUseCase(
        **_post_use_case_dependencies(
            post_repository=FakeBlogPostRepository(),
            category_repository=category_repository,
            tag_repository=FakeBlogTagRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(MediaReferenceNotFoundError):
        await use_case.execute(
            CreateBlogPostCommand(
                title="Building APIs",
                excerpt="Excerpt",
                content="Content",
                category_id=category.id,
                actor_id=uuid4(),
                cover_media_id=media_id,
            )
        )


@pytest.mark.asyncio
async def test_create_blog_post_rejects_missing_tag(fixed_clock: FixedClock) -> None:
    category = BlogCategoryFactory.create()
    tag_id = uuid4()
    use_case = CreateBlogPostUseCase(
        **_post_use_case_dependencies(
            post_repository=FakeBlogPostRepository(),
            category_repository=FakeBlogCategoryRepository(
                categories={category.id: category}
            ),
            tag_repository=FakeBlogTagRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(TagReferenceNotFoundError):
        await use_case.execute(
            CreateBlogPostCommand(
                title="Building APIs",
                excerpt="Excerpt",
                content="Content",
                category_id=category.id,
                actor_id=uuid4(),
                tags=[BlogPostTagCommand(tag_id=tag_id)],
            )
        )


@pytest.mark.asyncio
async def test_create_blog_post_rejects_missing_technology(
    fixed_clock: FixedClock,
) -> None:
    category = BlogCategoryFactory.create()
    technology_id = uuid4()
    use_case = CreateBlogPostUseCase(
        **_post_use_case_dependencies(
            post_repository=FakeBlogPostRepository(),
            category_repository=FakeBlogCategoryRepository(
                categories={category.id: category}
            ),
            tag_repository=FakeBlogTagRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(TechnologyReferenceNotFoundError):
        await use_case.execute(
            CreateBlogPostCommand(
                title="Building APIs",
                excerpt="Excerpt",
                content="Content",
                category_id=category.id,
                actor_id=uuid4(),
                technologies=[
                    BlogPostTechnologyCommand(
                        technology_id=technology_id,
                        display_order=0,
                    )
                ],
            )
        )


@pytest.mark.asyncio
async def test_create_blog_post_rejects_missing_related_post(
    fixed_clock: FixedClock,
) -> None:
    category = BlogCategoryFactory.create()
    related_id = uuid4()
    use_case = CreateBlogPostUseCase(
        **_post_use_case_dependencies(
            post_repository=FakeBlogPostRepository(),
            category_repository=FakeBlogCategoryRepository(
                categories={category.id: category}
            ),
            tag_repository=FakeBlogTagRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(RelatedBlogPostReferenceNotFoundError):
        await use_case.execute(
            CreateBlogPostCommand(
                title="Building APIs",
                excerpt="Excerpt",
                content="Content",
                category_id=category.id,
                actor_id=uuid4(),
                related_posts=[
                    BlogPostRelatedPostCommand(
                        related_post_id=related_id,
                        display_order=0,
                    )
                ],
            )
        )


@pytest.mark.asyncio
async def test_create_blog_post_maps_duplicate_slug(fixed_clock: FixedClock) -> None:
    category = BlogCategoryFactory.create()
    existing = BlogPostFactory.create_draft(slug="duplicate-slug")
    repository = FakeBlogPostRepository(posts={existing.id: existing})
    use_case = CreateBlogPostUseCase(
        **_post_use_case_dependencies(
            post_repository=repository,
            category_repository=FakeBlogCategoryRepository(
                categories={category.id: category}
            ),
            tag_repository=FakeBlogTagRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(DuplicateBlogPostSlugError):
        await use_case.execute(
            CreateBlogPostCommand(
                title="Another Post",
                excerpt="Excerpt",
                content="Content",
                category_id=category.id,
                actor_id=uuid4(),
                slug="duplicate-slug",
            )
        )


@pytest.mark.asyncio
async def test_publish_blog_post_dispatches_event(fixed_clock: FixedClock) -> None:
    post = BlogPostFactory.create_draft()
    repository = FakeBlogPostRepository(posts={post.id: post})
    dispatcher = FakeEventDispatcher()
    use_case = PublishBlogPostUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_post_repository_factory(repository),
        event_dispatcher=dispatcher,
        media_publication_port=FakeMediaPublicationPort(),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        PublishBlogPostCommand(blog_post_id=post.id, actor_id=uuid4())
    )

    assert result.publication_status == PublicationStatus.PUBLISHED
    assert len(dispatcher.events) == 1
    assert isinstance(dispatcher.events[0], BlogPostPublishedEvent)


@pytest.mark.asyncio
async def test_archive_blog_post_dispatches_event(fixed_clock: FixedClock) -> None:
    post = BlogPostFactory.create_published()
    repository = FakeBlogPostRepository(posts={post.id: post})
    dispatcher = FakeEventDispatcher()
    use_case = ArchiveBlogPostUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_post_repository_factory(repository),
        event_dispatcher=dispatcher,
        clock=fixed_clock,
    )

    result = await use_case.execute(
        ArchiveBlogPostCommand(blog_post_id=post.id, actor_id=uuid4())
    )

    assert result.publication_status == PublicationStatus.ARCHIVED
    assert isinstance(dispatcher.events[0], BlogPostArchivedEvent)


@pytest.mark.asyncio
async def test_publish_archived_blog_post(fixed_clock: FixedClock) -> None:
    post = BlogPostFactory.create_published(publication_status=PublicationStatus.ARCHIVED)
    repository = FakeBlogPostRepository(posts={post.id: post})
    use_case = PublishBlogPostUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_post_repository_factory(repository),
        event_dispatcher=FakeEventDispatcher(),
        media_publication_port=FakeMediaPublicationPort(),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        PublishBlogPostCommand(blog_post_id=post.id, actor_id=uuid4())
    )

    assert result.publication_status == PublicationStatus.PUBLISHED


@pytest.mark.asyncio
async def test_update_blog_post_rejects_featured_on_draft(
    fixed_clock: FixedClock,
) -> None:
    post = BlogPostFactory.create_draft()
    category = BlogCategoryFactory.create(id=post.category_id)
    repository = FakeBlogPostRepository(posts={post.id: post})
    use_case = UpdateBlogPostUseCase(
        **_post_use_case_dependencies(
            post_repository=repository,
            category_repository=FakeBlogCategoryRepository(
                categories={category.id: category}
            ),
            tag_repository=FakeBlogTagRepository(),
            fixed_clock=fixed_clock,
        ),
        media_publication_port=FakeMediaPublicationPort(),
    )

    with pytest.raises(InvalidBlogPostOperationError, match="Featured"):
        await use_case.execute(
            UpdateBlogPostCommand(
                blog_post_id=post.id,
                title=post.title,
                excerpt=post.excerpt,
                content=post.content,
                category_id=post.category_id,
                is_featured=True,
                actor_id=uuid4(),
                slug=post.slug,
            )
        )


@pytest.mark.asyncio
async def test_delete_blog_post_soft_deletes(fixed_clock: FixedClock) -> None:
    post = BlogPostFactory.create_draft()
    repository = FakeBlogPostRepository(posts={post.id: post})
    use_case = DeleteBlogPostUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_post_repository_factory(repository),
        clock=fixed_clock,
    )

    await use_case.execute(
        DeleteBlogPostCommand(blog_post_id=post.id, actor_id=uuid4())
    )

    assert repository.saved[post.id].is_deleted is True


@pytest.mark.asyncio
async def test_get_blog_post_raises_not_found() -> None:
    use_case = GetBlogPostUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_post_repository_factory(FakeBlogPostRepository()),
    )

    with pytest.raises(BlogPostNotFoundError):
        await use_case.execute(GetBlogPostQuery(blog_post_id=uuid4()))


@pytest.mark.asyncio
async def test_list_blog_posts_returns_paginated_results() -> None:
    post = BlogPostFactory.create_draft()
    repository = FakeBlogPostRepository(posts={post.id: post})
    use_case = ListBlogPostsUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_post_repository_factory(repository),
    )

    result = await use_case.execute(ListBlogPostsQuery(page=1, page_size=20))

    assert result.total == 1
    assert result.items[0].slug == post.slug


@pytest.mark.asyncio
async def test_create_blog_post_with_valid_references(
    fixed_clock: FixedClock,
) -> None:
    category = BlogCategoryFactory.create()
    tag = BlogTagFactory.create()
    related = BlogPostFactory.create_draft(
        slug="related-post",
        category_id=category.id,
    )
    technology_id = uuid4()
    media_id = uuid4()
    post_repository = FakeBlogPostRepository(posts={related.id: related})
    category_repository = FakeBlogCategoryRepository(
        categories={category.id: category}
    )
    tag_repository = FakeBlogTagRepository(tags={tag.id: tag})
    use_case = CreateBlogPostUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_post_repository_factory(post_repository),
        category_repository_factory=fake_category_repository_factory(
            category_repository
        ),
        tag_repository_factory=fake_tag_repository_factory(tag_repository),
        media_asset_existence_port=FakeMediaAssetExistencePort(
            existing_ids={media_id}
        ),
        technology_existence_port=FakeTechnologyExistencePort(
            existing_ids={technology_id}
        ),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        CreateBlogPostCommand(
            title="Building APIs",
            excerpt="Excerpt",
            content="Content",
            category_id=category.id,
            actor_id=uuid4(),
            cover_media_id=media_id,
            tags=[BlogPostTagCommand(tag_id=tag.id)],
            technologies=[
                BlogPostTechnologyCommand(
                    technology_id=technology_id,
                    display_order=0,
                )
            ],
            related_posts=[
                BlogPostRelatedPostCommand(
                    related_post_id=related.id,
                    display_order=0,
                )
            ],
        )
    )

    assert len(result.tags) == 1
    assert len(result.technologies) == 1
    assert len(result.related_posts) == 1


@pytest.mark.asyncio
async def test_create_blog_post_rejects_past_publish_at(fixed_clock: FixedClock) -> None:
    category = BlogCategoryFactory.create()
    use_case = CreateBlogPostUseCase(
        **_post_use_case_dependencies(
            post_repository=FakeBlogPostRepository(),
            category_repository=FakeBlogCategoryRepository(
                categories={category.id: category}
            ),
            tag_repository=FakeBlogTagRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(InvalidBlogPostOperationError, match="publish_at"):
        await use_case.execute(
            CreateBlogPostCommand(
                title="Building APIs",
                excerpt="Excerpt",
                content="Content",
                category_id=category.id,
                actor_id=uuid4(),
                publish_at=fixed_clock.now() - timedelta(minutes=1),
            )
        )
