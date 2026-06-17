from datetime import UTC, datetime
from uuid import uuid4

import pytest

from core.security.clock import Clock
from tests.unit.media.application.fakes import FakeMediaPublicationPort
from tests.unit.blog.application.fakes import (
    FakeBlogPostRepository,
    FakeEventDispatcher,
    FakeUnitOfWork,
    fake_post_repository_factory,
    fake_unit_of_work_factory,
)
from tests.unit.blog.conftest import BlogPostFactory
from tests.unit.scheduled_publication.fakes import FakeBackgroundJobProvider

from modules.blog.application.use_cases.publish_blog_post_use_case import (
    PublishBlogPostUseCase,
)
from modules.blog.domain.events.blog_events import BlogPostPublishedEvent
from modules.scheduled_publication.application.queries.scheduled_publication_queries import (
    GetDueScheduledBlogPostsQuery,
    PublishScheduledBlogPostCommand,
)
from modules.scheduled_publication.application.services.scheduled_publication_service import (
    ScheduledPublicationService,
)
from modules.scheduled_publication.application.use_cases.due_scheduled_content_query_use_cases import (  # noqa: E501
    GetDueScheduledAiShowcaseEntriesUseCase,
    GetDueScheduledArchitectureEntriesUseCase,
    GetDueScheduledBlogPostsUseCase,
)
from modules.scheduled_publication.application.use_cases.publish_scheduled_content_use_cases import (  # noqa: E501
    PublishScheduledBlogPostUseCase,
)
from modules.scheduled_publication.domain.enums.scheduled_content_type import (
    ScheduledContentType,
)
from modules.scheduled_publication.domain.read_models.due_scheduled_content_item import (
    DueScheduledContentItem,
)
from modules.scheduled_publication.application.contracts.publication_job_names import (
    PUBLISH_SCHEDULED_AI_SHOWCASE_ENTRY_JOB_NAME,
    PUBLISH_SCHEDULED_ARCHITECTURE_ENTRY_JOB_NAME,
    PUBLISH_SCHEDULED_BLOG_POST_JOB_NAME,
)
from modules.scheduled_publication.application.contracts.publication_job_payloads import (
    PublishScheduledBlogPostJobPayload,
)
from shared.domain.enums.publication_status import PublicationStatus


class FixedClock(Clock):
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


@pytest.fixture
def fixed_clock() -> FixedClock:
    return FixedClock(datetime(2026, 1, 1, tzinfo=UTC))


class FakeDueScheduledBlogPostReadRepository:
    def __init__(self, items: list[DueScheduledContentItem]) -> None:
        self._items = items
        self.last_reference_time: datetime | None = None

    async def list_due_for_publication(
        self,
        *,
        reference_time: datetime,
        limit: int,
    ) -> list[DueScheduledContentItem]:
        self.last_reference_time = reference_time
        return self._items[:limit]


class FakeDueScheduledArchitectureEntryReadRepository:
    def __init__(self, items: list[DueScheduledContentItem] | None = None) -> None:
        self._items = items or []

    async def list_due_for_publication(
        self,
        *,
        reference_time: datetime,
        limit: int,
    ) -> list[DueScheduledContentItem]:
        return self._items[:limit]


class FakeDueScheduledAiShowcaseEntryReadRepository:
    def __init__(self, items: list[DueScheduledContentItem] | None = None) -> None:
        self._items = items or []

    async def list_due_for_publication(
        self,
        *,
        reference_time: datetime,
        limit: int,
    ) -> list[DueScheduledContentItem]:
        return self._items[:limit]


def _build_get_due_blog_posts_use_case(
    *,
    items: list[DueScheduledContentItem],
    clock: Clock,
) -> GetDueScheduledBlogPostsUseCase:
    repository = FakeDueScheduledBlogPostReadRepository(items)

    class _SessionFactory:
        async def __aenter__(self):
            return object()

        async def __aexit__(self, exc_type, exc, tb):
            return None

    return GetDueScheduledBlogPostsUseCase(
        session_factory=lambda: _SessionFactory(),  # type: ignore[arg-type]
        repository_factory=lambda _session: repository,
        clock=clock,
    )


def _build_get_due_architecture_entries_use_case(
    *,
    items: list[DueScheduledContentItem] | None = None,
    clock: Clock,
) -> GetDueScheduledArchitectureEntriesUseCase:
    repository = FakeDueScheduledArchitectureEntryReadRepository(items)

    class _SessionFactory:
        async def __aenter__(self):
            return object()

        async def __aexit__(self, exc_type, exc, tb):
            return None

    return GetDueScheduledArchitectureEntriesUseCase(
        session_factory=lambda: _SessionFactory(),  # type: ignore[arg-type]
        repository_factory=lambda _session: repository,
        clock=clock,
    )


def _build_get_due_ai_showcase_entries_use_case(
    *,
    items: list[DueScheduledContentItem] | None = None,
    clock: Clock,
) -> GetDueScheduledAiShowcaseEntriesUseCase:
    repository = FakeDueScheduledAiShowcaseEntryReadRepository(items)

    class _SessionFactory:
        async def __aenter__(self):
            return object()

        async def __aexit__(self, exc_type, exc, tb):
            return None

    return GetDueScheduledAiShowcaseEntriesUseCase(
        session_factory=lambda: _SessionFactory(),  # type: ignore[arg-type]
        repository_factory=lambda _session: repository,
        clock=clock,
    )


@pytest.mark.asyncio
async def test_scheduled_publication_service_enqueues_due_blog_posts(
    fixed_clock: FixedClock,
) -> None:
    actor_id = uuid4()
    content_id = uuid4()
    due_item = DueScheduledContentItem(
        content_id=content_id,
        actor_id=actor_id,
        content_type=ScheduledContentType.BLOG,
    )
    job_provider = FakeBackgroundJobProvider()
    service = ScheduledPublicationService(
        get_due_blog_posts_use_case=_build_get_due_blog_posts_use_case(
            items=[due_item],
            clock=fixed_clock,
        ),
        get_due_architecture_entries_use_case=_build_get_due_architecture_entries_use_case(
            clock=fixed_clock,
        ),
        get_due_ai_showcase_entries_use_case=_build_get_due_ai_showcase_entries_use_case(
            clock=fixed_clock,
        ),
        background_job_provider=job_provider,
    )

    enqueued_count = await service.enqueue_due_publications()

    assert enqueued_count == 1
    assert len(job_provider.enqueued) == 1
    assert job_provider.enqueued[0].job_name == PUBLISH_SCHEDULED_BLOG_POST_JOB_NAME
    payload = job_provider.enqueued[0].payload
    assert isinstance(payload, PublishScheduledBlogPostJobPayload)
    assert payload.blog_post_id == content_id
    assert payload.actor_id == actor_id


@pytest.mark.asyncio
async def test_get_due_scheduled_blog_posts_uses_clock_reference_time(
    fixed_clock: FixedClock,
) -> None:
    repository = FakeDueScheduledBlogPostReadRepository([])
    captured: dict[str, datetime] = {}

    class _TrackingRepository(FakeDueScheduledBlogPostReadRepository):
        async def list_due_for_publication(
            self,
            *,
            reference_time: datetime,
            limit: int,
        ) -> list[DueScheduledContentItem]:
            captured["reference_time"] = reference_time
            return []

    repository = _TrackingRepository([])

    class _SessionFactory:
        async def __aenter__(self):
            return object()

        async def __aexit__(self, exc_type, exc, tb):
            return None

    use_case = GetDueScheduledBlogPostsUseCase(
        session_factory=lambda: _SessionFactory(),  # type: ignore[arg-type]
        repository_factory=lambda _session: repository,
        clock=fixed_clock,
    )

    await use_case.execute(GetDueScheduledBlogPostsQuery(limit=10))

    assert captured["reference_time"] == fixed_clock.now()


@pytest.mark.asyncio
async def test_publish_scheduled_blog_post_delegates_to_publish_use_case(
    fixed_clock: FixedClock,
) -> None:
    post = BlogPostFactory.create_draft()
    actor_id = uuid4()
    repository = FakeBlogPostRepository(posts={post.id: post})
    dispatcher = FakeEventDispatcher()
    publish_use_case = PublishBlogPostUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_post_repository_factory(repository),
        event_dispatcher=dispatcher,
        media_publication_port=FakeMediaPublicationPort(),
        clock=fixed_clock,
    )
    use_case = PublishScheduledBlogPostUseCase(
        publish_blog_post_use_case=publish_use_case,
    )

    result = await use_case.execute(
        PublishScheduledBlogPostCommand(
            blog_post_id=post.id,
            actor_id=actor_id,
        )
    )

    assert result.publication_status == PublicationStatus.PUBLISHED
    assert len(dispatcher.events) == 1
    assert isinstance(dispatcher.events[0], BlogPostPublishedEvent)


@pytest.mark.asyncio
async def test_scheduled_publication_service_enqueues_all_content_types(
    fixed_clock: FixedClock,
) -> None:
    actor_id = uuid4()
    job_provider = FakeBackgroundJobProvider()
    service = ScheduledPublicationService(
        get_due_blog_posts_use_case=_build_get_due_blog_posts_use_case(
            items=[
                DueScheduledContentItem(
                    content_id=uuid4(),
                    actor_id=actor_id,
                    content_type=ScheduledContentType.BLOG,
                )
            ],
            clock=fixed_clock,
        ),
        get_due_architecture_entries_use_case=_build_get_due_architecture_entries_use_case(
            items=[
                DueScheduledContentItem(
                    content_id=uuid4(),
                    actor_id=actor_id,
                    content_type=ScheduledContentType.ARCHITECTURE,
                )
            ],
            clock=fixed_clock,
        ),
        get_due_ai_showcase_entries_use_case=_build_get_due_ai_showcase_entries_use_case(
            items=[
                DueScheduledContentItem(
                    content_id=uuid4(),
                    actor_id=actor_id,
                    content_type=ScheduledContentType.AI_SHOWCASE,
                )
            ],
            clock=fixed_clock,
        ),
        background_job_provider=job_provider,
    )

    enqueued_count = await service.enqueue_due_publications()

    assert enqueued_count == 3
    job_names = {job.job_name for job in job_provider.enqueued}
    assert job_names == {
        PUBLISH_SCHEDULED_BLOG_POST_JOB_NAME,
        PUBLISH_SCHEDULED_ARCHITECTURE_ENTRY_JOB_NAME,
        PUBLISH_SCHEDULED_AI_SHOWCASE_ENTRY_JOB_NAME,
    }
