from datetime import UTC, datetime
from uuid import UUID

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker
from tests.unit.architecture.conftest import ArchitectureEntryFactory
from tests.unit.auth.conftest import UserFactory

from core.events.event_dispatcher import EventDispatcher
from core.security.clock import Clock
from core.uuid7 import uuid7
from infra.bootstrap.media import get_media_publication_port
from infra.database.session import create_session_factory
from infra.database.unit_of_work import create_unit_of_work
from modules.architecture.application.use_cases.publish_architecture_entry_use_case import (  # noqa: E501
    PublishArchitectureEntryUseCase,
)
from modules.architecture.domain.events.architecture_events import (
    ArchitectureEntryPublishedEvent,
)
from modules.architecture.infrastructure.repositories.sqlalchemy_architecture_entry_repository import (  # noqa: E501
    SqlAlchemyArchitectureEntryRepository,
)
from modules.auth.infrastructure.repositories.sqlalchemy_user_repository import (
    SqlAlchemyUserRepository,
)
from modules.scheduled_publication.application.queries.scheduled_publication_queries import (
    GetDueScheduledArchitectureEntriesQuery,
    PublishScheduledArchitectureEntryCommand,
)
from modules.scheduled_publication.application.use_cases.due_scheduled_content_query_use_cases import (  # noqa: E501
    GetDueScheduledArchitectureEntriesUseCase,
)
from modules.scheduled_publication.application.use_cases.publish_scheduled_content_use_cases import (  # noqa: E501
    PublishScheduledArchitectureEntryUseCase,
)
from modules.scheduled_publication.infrastructure.repositories.sqlalchemy_due_scheduled_architecture_entry_read_repository import (  # noqa: E501
    SqlAlchemyDueScheduledArchitectureEntryReadRepository,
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
        email="scheduled-arch@example.com",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    async with session_factory() as session:
        await SqlAlchemyUserRepository(session).save(user)
        await session.commit()
    return user.id


@pytest.mark.asyncio
async def test_due_scheduled_architecture_entry_read_repository_detects_due_drafts(
    db_engine,
) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    reference_time = datetime(2026, 6, 15, 12, 0, tzinfo=UTC)

    due_entry = ArchitectureEntryFactory.create(
        id=uuid7(),
        slug="due-architecture",
        created_by=user_id,
        updated_by=user_id,
        publish_at=datetime(2026, 6, 15, 11, 0, tzinfo=UTC),
        created_at=datetime(2026, 6, 1, tzinfo=UTC),
    )
    future_entry = ArchitectureEntryFactory.create(
        id=uuid7(),
        slug="future-architecture",
        created_by=user_id,
        updated_by=user_id,
        publish_at=datetime(2026, 6, 16, tzinfo=UTC),
        created_at=datetime(2026, 6, 1, tzinfo=UTC),
    )
    published_entry = ArchitectureEntryFactory.create_published(
        id=uuid7(),
        slug="published-architecture",
        created_by=user_id,
        updated_by=user_id,
        publish_at=datetime(2026, 6, 14, tzinfo=UTC),
        created_at=datetime(2026, 6, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        repository = SqlAlchemyArchitectureEntryRepository(session)
        await repository.save(due_entry)
        await repository.save(future_entry)
        await repository.save(published_entry)
        await session.commit()

    async with session_factory() as session:
        read_repository = SqlAlchemyDueScheduledArchitectureEntryReadRepository(session)
        due_items = await read_repository.list_due_for_publication(
            reference_time=reference_time,
            limit=10,
        )

    assert len(due_items) == 1
    assert due_items[0].content_id == due_entry.id
    assert due_items[0].actor_id == user_id


@pytest.mark.asyncio
async def test_scheduled_architecture_publication_flow_publishes_due_draft_and_dispatches_event(  # noqa: E501
    db_engine,
) -> None:
    session_factory = create_session_factory(db_engine)
    user_id = await _seed_user(session_factory)
    reference_time = datetime(2026, 6, 15, 12, 0, tzinfo=UTC)
    clock = FixedClock(reference_time)

    due_entry = ArchitectureEntryFactory.create(
        id=uuid7(),
        slug="scheduled-architecture",
        created_by=user_id,
        updated_by=user_id,
        publish_at=datetime(2026, 6, 15, 11, 30, tzinfo=UTC),
        created_at=datetime(2026, 6, 1, tzinfo=UTC),
    )

    async with session_factory() as session:
        await SqlAlchemyArchitectureEntryRepository(session).save(due_entry)
        await session.commit()

    get_due_use_case = GetDueScheduledArchitectureEntriesUseCase(
        session_factory=session_factory,
        repository_factory=SqlAlchemyDueScheduledArchitectureEntryReadRepository,
        clock=clock,
    )
    due_items = await get_due_use_case.execute(
        GetDueScheduledArchitectureEntriesQuery(limit=10)
    )
    assert len(due_items) == 1

    dispatcher = RecordingEventDispatcher()
    publish_scheduled_use_case = PublishScheduledArchitectureEntryUseCase(
        publish_architecture_entry_use_case=PublishArchitectureEntryUseCase(
            unit_of_work_factory=lambda: create_unit_of_work(session_factory),
            repository_factory=SqlAlchemyArchitectureEntryRepository,
            event_dispatcher=dispatcher,
            media_publication_port=get_media_publication_port(),
            clock=clock,
        ),
    )

    result = await publish_scheduled_use_case.execute(
        PublishScheduledArchitectureEntryCommand(
            architecture_entry_id=due_items[0].content_id,
            actor_id=due_items[0].actor_id,
        )
    )

    assert result.publication_status == PublicationStatus.PUBLISHED
    assert len(dispatcher.events) == 1
    assert isinstance(dispatcher.events[0], ArchitectureEntryPublishedEvent)
    assert dispatcher.events[0].architecture_entry_id == due_entry.id

    async with session_factory() as session:
        persisted = await SqlAlchemyArchitectureEntryRepository(session).get_by_id(
            due_entry.id
        )

    assert persisted is not None
    assert persisted.publication_status == PublicationStatus.PUBLISHED
