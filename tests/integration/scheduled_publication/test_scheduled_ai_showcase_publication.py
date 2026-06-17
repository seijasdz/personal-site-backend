from datetime import UTC, datetime
from uuid import UUID

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker
from tests.unit.ai.conftest import AiShowcaseEntryFactory
from tests.unit.auth.conftest import UserFactory

from core.events.event_dispatcher import EventDispatcher
from core.security.clock import Clock
from core.uuid7 import uuid7
from infra.bootstrap.media import get_media_publication_port
from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.ai.application.use_cases.publish_ai_showcase_entry_use_case import (
    PublishAiShowcaseEntryUseCase,
)
from modules.ai.domain.events.ai_showcase_events import AiShowcaseEntryPublishedEvent
from modules.ai.infrastructure.repositories.sqlalchemy_ai_showcase_entry_repository import (  # noqa: E501
    SqlAlchemyAiShowcaseEntryRepository,
)
from modules.auth.infrastructure.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from modules.scheduled_publication.application.queries.scheduled_publication_queries import (
    GetDueScheduledAiShowcaseEntriesQuery,
    PublishScheduledAiShowcaseEntryCommand,
)
from modules.scheduled_publication.application.use_cases.due_scheduled_content_query_use_cases import (  # noqa: E501
    GetDueScheduledAiShowcaseEntriesUseCase,
)
from modules.scheduled_publication.application.use_cases.publish_scheduled_content_use_cases import (  # noqa: E501
    PublishScheduledAiShowcaseEntryUseCase,
)
from modules.scheduled_publication.infrastructure.repositories.sqlalchemy_due_scheduled_ai_showcase_entry_read_repository import (  # noqa: E501
    SqlAlchemyDueScheduledAiShowcaseEntryReadRepository,
)
from shared.domain.enums.publication_status import PublicationStatus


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
        email="scheduled-ai@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    async with session_factory() as session:
        await SqlAlchemyUserRepository(session).save(user)
        await session.commit()
    return user.id


@pytest.mark.asyncio
async def test_due_scheduled_ai_showcase_entry_read_repository_detects_due_drafts(
    db_engine,
) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    reference_time = datetime(2026, 6, 15, 12, 0, tzinfo=UTC)

    due_entry = AiShowcaseEntryFactory.create(
        id=uuid7(),
        slug="due-ai-showcase",
        created_by=user_id,
        updated_by=user_id,
        publish_at=datetime(2026, 6, 15, 11, 0, tzinfo=UTC),
        created_at=datetime(2026, 6, 1, tzinfo=UTC),
    )
    future_entry = AiShowcaseEntryFactory.create(
        id=uuid7(),
        slug="future-ai-showcase",
        created_by=user_id,
        updated_by=user_id,
        publish_at=datetime(2026, 6, 16, tzinfo=UTC),
        created_at=datetime(2026, 6, 1, tzinfo=UTC),
    )
    published_entry = AiShowcaseEntryFactory.create_published(
        id=uuid7(),
        slug="published-ai-showcase",
        created_by=user_id,
        updated_by=user_id,
        publish_at=datetime(2026, 6, 14, tzinfo=UTC),
        created_at=datetime(2026, 6, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyAiShowcaseEntryRepository(session)
        await repository.save(due_entry)
        await repository.save(future_entry)
        await repository.save(published_entry)
        await session.commit()

    async with session_factory() as session:
        read_repository = SqlAlchemyDueScheduledAiShowcaseEntryReadRepository(session)
        due_items = await read_repository.list_due_for_publication(
            reference_time=reference_time,
            limit=10,
        )

    assert len(due_items) == 1
    assert due_items[0].content_id == due_entry.id
    assert due_items[0].actor_id == user_id


@pytest.mark.asyncio
async def test_scheduled_ai_showcase_publication_flow_publishes_due_draft_and_dispatches_event(  # noqa: E501
    db_engine,
) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    reference_time = datetime(2026, 6, 15, 12, 0, tzinfo=UTC)
    clock = FixedClock(reference_time)

    due_entry = AiShowcaseEntryFactory.create(
        id=uuid7(),
        slug="scheduled-ai-showcase",
        created_by=user_id,
        updated_by=user_id,
        publish_at=datetime(2026, 6, 15, 11, 30, tzinfo=UTC),
        created_at=datetime(2026, 6, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        await SqlAlchemyAiShowcaseEntryRepository(session).save(due_entry)
        await session.commit()

    get_due_use_case = GetDueScheduledAiShowcaseEntriesUseCase(
        session_factory=session_factory,
        repository_factory=SqlAlchemyDueScheduledAiShowcaseEntryReadRepository,
        clock=clock,
    )
    due_items = await get_due_use_case.execute(
        GetDueScheduledAiShowcaseEntriesQuery(limit=10)
    )
    assert len(due_items) == 1

    dispatcher = RecordingEventDispatcher()
    publish_scheduled_use_case = PublishScheduledAiShowcaseEntryUseCase(
        publish_ai_showcase_entry_use_case=PublishAiShowcaseEntryUseCase(
            unit_of_work_factory=lambda: create_unit_of_work(session_factory),
            repository_factory=SqlAlchemyAiShowcaseEntryRepository,
            event_dispatcher=dispatcher,
            media_publication_port=get_media_publication_port(),
            clock=clock,
        ),
    )

    result = await publish_scheduled_use_case.execute(
        PublishScheduledAiShowcaseEntryCommand(
            ai_showcase_entry_id=due_items[0].content_id,
            actor_id=due_items[0].actor_id,
        )
    )

    assert result.publication_status == PublicationStatus.PUBLISHED
    assert len(dispatcher.events) == 1
    assert isinstance(dispatcher.events[0], AiShowcaseEntryPublishedEvent)
    assert dispatcher.events[0].ai_showcase_entry_id == due_entry.id

    async with session_factory() as session:
        persisted = await SqlAlchemyAiShowcaseEntryRepository(session).get_by_id(
            due_entry.id
        )

    assert persisted is not None
    assert persisted.publication_status == PublicationStatus.PUBLISHED
