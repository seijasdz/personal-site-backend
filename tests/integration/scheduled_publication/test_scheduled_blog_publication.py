from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker
from tests.unit.auth.conftest import UserFactory
from tests.unit.blog.conftest import BlogCategoryFactory, BlogPostFactory

from core.events.event_dispatcher import EventDispatcher
from core.security.clock import Clock
from core.uuid7 import uuid7
from infra.bootstrap.media import get_media_publication_port
from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.auth.infrastructure.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from modules.blog.domain.events.blog_events import BlogPostPublishedEvent
from modules.blog.infrastructure.repositories.sqlalchemy_blog_category_repository import (  # noqa: E501
    SqlAlchemyBlogCategoryRepository,
)
from modules.blog.infrastructure.repositories.sqlalchemy_blog_post_repository import (
    SqlAlchemyBlogPostRepository,
)
from modules.scheduled_publication.application.queries.scheduled_publication_queries import (
    GetDueScheduledBlogPostsQuery,
    PublishScheduledBlogPostCommand,
)
from modules.scheduled_publication.application.use_cases.due_scheduled_content_query_use_cases import (  # noqa: E501
    GetDueScheduledBlogPostsUseCase,
)
from modules.scheduled_publication.application.use_cases.publish_scheduled_content_use_cases import (  # noqa: E501
    PublishScheduledBlogPostUseCase,
)
from modules.scheduled_publication.infrastructure.repositories.sqlalchemy_due_scheduled_blog_post_read_repository import (  # noqa: E501
    SqlAlchemyDueScheduledBlogPostReadRepository,
)
from shared.domain.enums.publication_status import PublicationStatus

from modules.blog.application.use_cases.publish_blog_post_use_case import (
    PublishBlogPostUseCase,
)


class FixedClock(Clock):
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


class RecordingEventDispatcher(EventDispatcher):
    def __init__(self) -> None:
        self.events: list[object] = []

    async def dispatch(self, event: object) -> None:
        self.events.append(event)


async def _seed_user(session_factory: async_sessionmaker) -> UUID:
    user = UserFactory.create(
        email="scheduled-pub@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    async with session_factory() as session:
        await SqlAlchemyUserRepository(session).save(user)
        await session.commit()
    return user.id


async def _seed_category(
    session_factory: async_sessionmaker,
    *,
    user_id: UUID,
) -> UUID:
    category = BlogCategoryFactory.create(
        id=uuid7(),
        created_by=user_id,
        updated_by=user_id,
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    async with session_factory() as session:
        await SqlAlchemyBlogCategoryRepository(session).save(category)
        await session.commit()
    return category.id


@pytest.mark.asyncio
async def test_due_scheduled_blog_post_read_repository_detects_due_draft_posts(
    db_engine,
) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    category_id = await _seed_category(session_factory, user_id=user_id)
    reference_time = datetime(2026, 6, 15, 12, 0, tzinfo=UTC)

    due_post = BlogPostFactory.create(
        id=uuid7(),
        slug="due-post",
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        publish_at=datetime(2026, 6, 15, 11, 0, tzinfo=UTC),
        created_at=datetime(2026, 6, 1, tzinfo=UTC),
    )
    future_post = BlogPostFactory.create(
        id=uuid7(),
        slug="future-post",
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        publish_at=datetime(2026, 6, 16, tzinfo=UTC),
        created_at=datetime(2026, 6, 1, tzinfo=UTC),
    )
    published_post = BlogPostFactory.create_published(
        id=uuid7(),
        slug="published-post",
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        publish_at=datetime(2026, 6, 14, tzinfo=UTC),
        created_at=datetime(2026, 6, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyBlogPostRepository(session)
        await repository.save(due_post)
        await repository.save(future_post)
        await repository.save(published_post)
        await session.commit()

    async with session_factory() as session:
        read_repository = SqlAlchemyDueScheduledBlogPostReadRepository(session)
        due_items = await read_repository.list_due_for_publication(
            reference_time=reference_time,
            limit=10,
        )

    assert len(due_items) == 1
    assert due_items[0].content_id == due_post.id
    assert due_items[0].actor_id == user_id


@pytest.mark.asyncio
async def test_scheduled_blog_publication_flow_publishes_due_draft_and_dispatches_event(
    db_engine,
) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    category_id = await _seed_category(session_factory, user_id=user_id)
    reference_time = datetime(2026, 6, 15, 12, 0, tzinfo=UTC)
    clock = FixedClock(reference_time)

    due_post = BlogPostFactory.create(
        id=uuid7(),
        slug="scheduled-to-publish",
        category_id=category_id,
        created_by=user_id,
        updated_by=user_id,
        publish_at=datetime(2026, 6, 15, 11, 30, tzinfo=UTC),
        created_at=datetime(2026, 6, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        await SqlAlchemyBlogPostRepository(session).save(due_post)
        await session.commit()

    get_due_use_case = GetDueScheduledBlogPostsUseCase(
        session_factory=session_factory,
        repository_factory=SqlAlchemyDueScheduledBlogPostReadRepository,
        clock=clock,
    )
    due_items = await get_due_use_case.execute(GetDueScheduledBlogPostsQuery(limit=10))
    assert len(due_items) == 1

    dispatcher = RecordingEventDispatcher()
    publish_scheduled_use_case = PublishScheduledBlogPostUseCase(
        publish_blog_post_use_case=PublishBlogPostUseCase(
            unit_of_work_factory=lambda: create_unit_of_work(session_factory),
            repository_factory=SqlAlchemyBlogPostRepository,
            event_dispatcher=dispatcher,
            media_publication_port=get_media_publication_port(),
            clock=clock,
        ),
    )

    result = await publish_scheduled_use_case.execute(
        PublishScheduledBlogPostCommand(
            blog_post_id=due_items[0].content_id,
            actor_id=due_items[0].actor_id,
        )
    )

    assert result.publication_status == PublicationStatus.PUBLISHED
    assert len(dispatcher.events) == 1
    assert isinstance(dispatcher.events[0], BlogPostPublishedEvent)
    assert dispatcher.events[0].blog_post_id == due_post.id

    async with session_factory() as session:
        persisted = await SqlAlchemyBlogPostRepository(session).get_by_id(due_post.id)

    assert persisted is not None
    assert persisted.publication_status == PublicationStatus.PUBLISHED
