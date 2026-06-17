from datetime import UTC, datetime
from uuid import uuid4

import pytest
from tests.unit.media.application.fakes import FakeMediaPublicationPort
from tests.unit.ai.application.fakes import (
    FakeAiShowcaseEntryRepository,
    FakeEventDispatcher,
    FakeMediaAssetExistencePort,
    FakeTechnologyExistencePort,
    FakeUnitOfWork,
    fake_entry_repository_factory,
    fake_unit_of_work_factory,
)
from tests.unit.ai.conftest import AiShowcaseEntryFactory

from core.security.clock import Clock
from modules.ai.application.commands.ai_showcase_entry_commands import (
    AiShowcaseRelatedEntryCommand,
    AiShowcaseTechnologyCommand,
    ArchiveAiShowcaseEntryCommand,
    CreateAiShowcaseEntryCommand,
    DeleteAiShowcaseEntryCommand,
    PublishAiShowcaseEntryCommand,
    UpdateAiShowcaseEntryCommand,
)
from modules.ai.application.exceptions.ai_showcase_application_errors import (
    AiShowcaseEntryNotFoundError,
    InvalidAiShowcaseEntryOperationError,
    MediaReferenceNotFoundError,
    RelatedAiShowcaseEntryReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.ai.application.queries.ai_showcase_entry_queries import (
    GetAiShowcaseEntryQuery,
    ListAiShowcaseEntriesQuery,
)
from modules.ai.application.use_cases.archive_ai_showcase_entry_use_case import (
    ArchiveAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.ai_showcase_entry_query_use_cases import (
    GetAiShowcaseEntryUseCase,
    ListAiShowcaseEntriesUseCase,
)
from modules.ai.application.use_cases.create_ai_showcase_entry_use_case import (
    CreateAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.delete_ai_showcase_entry_use_case import (
    DeleteAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.publish_ai_showcase_entry_use_case import (
    PublishAiShowcaseEntryUseCase,
)
from modules.ai.application.use_cases.update_ai_showcase_entry_use_case import (
    UpdateAiShowcaseEntryUseCase,
)
from modules.ai.domain.events.ai_showcase_events import (
    AiShowcaseEntryArchivedEvent,
    AiShowcaseEntryPublishedEvent,
)
from modules.ai.domain.exceptions.ai_showcase_errors import (
    DuplicateAiShowcaseEntrySlugError,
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


def _entry_use_case_dependencies(
    *,
    entry_repository: FakeAiShowcaseEntryRepository,
    fixed_clock: FixedClock,
) -> dict[str, object]:
    return {
        "unit_of_work_factory": fake_unit_of_work_factory(FakeUnitOfWork()),
        "repository_factory": fake_entry_repository_factory(entry_repository),
        "media_asset_existence_port": FakeMediaAssetExistencePort(),
        "technology_existence_port": FakeTechnologyExistencePort(),
        "clock": fixed_clock,
    }


@pytest.mark.asyncio
async def test_create_ai_showcase_entry_persists_draft(
    fixed_clock: FixedClock,
) -> None:
    entry_repository = FakeAiShowcaseEntryRepository()
    use_case = CreateAiShowcaseEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=entry_repository,
            fixed_clock=fixed_clock,
        )
    )

    result = await use_case.execute(
        CreateAiShowcaseEntryCommand(
            title="AI Demo",
            summary="Summary",
            content="Detailed AI showcase content.",
            actor_id=uuid4(),
            slug="system-design",
        )
    )

    assert result.publication_status == PublicationStatus.DRAFT
    assert len(entry_repository.saved) == 1


@pytest.mark.asyncio
async def test_create_ai_showcase_entry_rejects_missing_media(
    fixed_clock: FixedClock,
) -> None:
    media_id = uuid4()
    use_case = CreateAiShowcaseEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=FakeAiShowcaseEntryRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(MediaReferenceNotFoundError):
        await use_case.execute(
            CreateAiShowcaseEntryCommand(
                title="AI Demo",
                summary="Summary",
                content="Content",
                actor_id=uuid4(),
                cover_media_id=media_id,
            )
        )


@pytest.mark.asyncio
async def test_create_ai_showcase_entry_rejects_missing_technology(
    fixed_clock: FixedClock,
) -> None:
    technology_id = uuid4()
    use_case = CreateAiShowcaseEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=FakeAiShowcaseEntryRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(TechnologyReferenceNotFoundError):
        await use_case.execute(
            CreateAiShowcaseEntryCommand(
                title="AI Demo",
                summary="Summary",
                content="Content",
                actor_id=uuid4(),
                technologies=[
                    AiShowcaseTechnologyCommand(
                        technology_id=technology_id,
                        display_order=0,
                    )
                ],
            )
        )


@pytest.mark.asyncio
async def test_create_ai_showcase_entry_rejects_missing_related_entry(
    fixed_clock: FixedClock,
) -> None:
    related_id = uuid4()
    use_case = CreateAiShowcaseEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=FakeAiShowcaseEntryRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(RelatedAiShowcaseEntryReferenceNotFoundError):
        await use_case.execute(
            CreateAiShowcaseEntryCommand(
                title="AI Demo",
                summary="Summary",
                content="Content",
                actor_id=uuid4(),
                related_entries=[
                    AiShowcaseRelatedEntryCommand(
                        related_entry_id=related_id,
                        display_order=0,
                    )
                ],
            )
        )


@pytest.mark.asyncio
async def test_create_ai_showcase_entry_maps_duplicate_slug(
    fixed_clock: FixedClock,
) -> None:
    existing = AiShowcaseEntryFactory.create_draft(slug="duplicate-slug")
    repository = FakeAiShowcaseEntryRepository(entries={existing.id: existing})
    use_case = CreateAiShowcaseEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=repository,
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(DuplicateAiShowcaseEntrySlugError):
        await use_case.execute(
            CreateAiShowcaseEntryCommand(
                title="Another Entry",
                summary="Summary",
                content="Content",
                actor_id=uuid4(),
                slug="duplicate-slug",
            )
        )


@pytest.mark.asyncio
async def test_publish_ai_showcase_entry_dispatches_event(
    fixed_clock: FixedClock,
) -> None:
    entry = AiShowcaseEntryFactory.create_draft()
    repository = FakeAiShowcaseEntryRepository(entries={entry.id: entry})
    dispatcher = FakeEventDispatcher()
    use_case = PublishAiShowcaseEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(repository),
        event_dispatcher=dispatcher,
        media_publication_port=FakeMediaPublicationPort(),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        PublishAiShowcaseEntryCommand(
            ai_showcase_entry_id=entry.id,
            actor_id=uuid4(),
        )
    )

    assert result.publication_status == PublicationStatus.PUBLISHED
    assert len(dispatcher.events) == 1
    assert isinstance(dispatcher.events[0], AiShowcaseEntryPublishedEvent)


@pytest.mark.asyncio
async def test_archive_ai_showcase_entry_dispatches_event(
    fixed_clock: FixedClock,
) -> None:
    entry = AiShowcaseEntryFactory.create_published()
    repository = FakeAiShowcaseEntryRepository(entries={entry.id: entry})
    dispatcher = FakeEventDispatcher()
    use_case = ArchiveAiShowcaseEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(repository),
        event_dispatcher=dispatcher,
        clock=fixed_clock,
    )

    result = await use_case.execute(
        ArchiveAiShowcaseEntryCommand(
            ai_showcase_entry_id=entry.id,
            actor_id=uuid4(),
        )
    )

    assert result.publication_status == PublicationStatus.ARCHIVED
    assert isinstance(dispatcher.events[0], AiShowcaseEntryArchivedEvent)


@pytest.mark.asyncio
async def test_publish_archived_ai_showcase_entry(
    fixed_clock: FixedClock,
) -> None:
    entry = AiShowcaseEntryFactory.create_published(
        publication_status=PublicationStatus.ARCHIVED
    )
    repository = FakeAiShowcaseEntryRepository(entries={entry.id: entry})
    use_case = PublishAiShowcaseEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(repository),
        event_dispatcher=FakeEventDispatcher(),
        media_publication_port=FakeMediaPublicationPort(),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        PublishAiShowcaseEntryCommand(
            ai_showcase_entry_id=entry.id,
            actor_id=uuid4(),
        )
    )

    assert result.publication_status == PublicationStatus.PUBLISHED


@pytest.mark.asyncio
async def test_update_ai_showcase_entry_rejects_featured_on_draft(
    fixed_clock: FixedClock,
) -> None:
    entry = AiShowcaseEntryFactory.create_draft()
    repository = FakeAiShowcaseEntryRepository(entries={entry.id: entry})
    use_case = UpdateAiShowcaseEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=repository,
            fixed_clock=fixed_clock,
        ),
        media_publication_port=FakeMediaPublicationPort(),
    )

    with pytest.raises(InvalidAiShowcaseEntryOperationError, match="Featured"):
        await use_case.execute(
            UpdateAiShowcaseEntryCommand(
                ai_showcase_entry_id=entry.id,
                title=entry.title,
                summary=entry.summary,
                content=entry.content,
                is_featured=True,
                actor_id=uuid4(),
                slug=entry.slug,
            )
        )


@pytest.mark.asyncio
async def test_delete_ai_showcase_entry_soft_deletes(
    fixed_clock: FixedClock,
) -> None:
    entry = AiShowcaseEntryFactory.create_draft()
    repository = FakeAiShowcaseEntryRepository(entries={entry.id: entry})
    use_case = DeleteAiShowcaseEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(repository),
        clock=fixed_clock,
    )

    await use_case.execute(
        DeleteAiShowcaseEntryCommand(
            ai_showcase_entry_id=entry.id,
            actor_id=uuid4(),
        )
    )

    assert repository.saved[entry.id].is_deleted is True


@pytest.mark.asyncio
async def test_get_ai_showcase_entry_raises_not_found() -> None:
    use_case = GetAiShowcaseEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(
            FakeAiShowcaseEntryRepository()
        ),
    )

    with pytest.raises(AiShowcaseEntryNotFoundError):
        await use_case.execute(
            GetAiShowcaseEntryQuery(ai_showcase_entry_id=uuid4())
        )


@pytest.mark.asyncio
async def test_list_ai_showcase_entries_returns_paginated_results() -> None:
    entry = AiShowcaseEntryFactory.create_draft()
    repository = FakeAiShowcaseEntryRepository(entries={entry.id: entry})
    use_case = ListAiShowcaseEntriesUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(repository),
    )

    result = await use_case.execute(ListAiShowcaseEntriesQuery(page=1, page_size=20))

    assert result.total == 1
    assert result.items[0].slug == entry.slug


@pytest.mark.asyncio
async def test_create_ai_showcase_entry_with_valid_references(
    fixed_clock: FixedClock,
) -> None:
    related = AiShowcaseEntryFactory.create_draft(slug="related-entry")
    technology_id = uuid4()
    media_id = uuid4()
    entry_repository = FakeAiShowcaseEntryRepository(entries={related.id: related})
    use_case = CreateAiShowcaseEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(entry_repository),
        media_asset_existence_port=FakeMediaAssetExistencePort(
            existing_ids={media_id}
        ),
        technology_existence_port=FakeTechnologyExistencePort(
            existing_ids={technology_id}
        ),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        CreateAiShowcaseEntryCommand(
            title="AI Demo",
            summary="Summary",
            content="Content",
            actor_id=uuid4(),
            cover_media_id=media_id,
            technologies=[
                AiShowcaseTechnologyCommand(
                    technology_id=technology_id,
                    display_order=0,
                )
            ],
            related_entries=[
                AiShowcaseRelatedEntryCommand(
                    related_entry_id=related.id,
                    display_order=0,
                )
            ],
        )
    )

    assert len(result.technologies) == 1
    assert len(result.related_entries) == 1


@pytest.mark.asyncio
async def test_update_ai_showcase_entry_persists_changes(
    fixed_clock: FixedClock,
) -> None:
    entry = AiShowcaseEntryFactory.create_published()
    repository = FakeAiShowcaseEntryRepository(entries={entry.id: entry})
    use_case = UpdateAiShowcaseEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=repository,
            fixed_clock=fixed_clock,
        ),
        media_publication_port=FakeMediaPublicationPort(),
    )

    result = await use_case.execute(
        UpdateAiShowcaseEntryCommand(
            ai_showcase_entry_id=entry.id,
            title="Updated Title",
            summary="Updated summary",
            content="Updated content",
            is_featured=True,
            actor_id=uuid4(),
            slug="updated-title",
        )
    )

    assert result.title == "Updated Title"
    assert result.is_featured is True
