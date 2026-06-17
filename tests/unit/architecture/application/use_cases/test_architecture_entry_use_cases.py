from datetime import UTC, datetime
from uuid import uuid4

import pytest
from tests.unit.media.application.fakes import FakeMediaPublicationPort
from tests.unit.architecture.application.fakes import (
    FakeArchitectureEntryRepository,
    FakeEventDispatcher,
    FakeMediaAssetExistencePort,
    FakeTechnologyExistencePort,
    FakeUnitOfWork,
    fake_entry_repository_factory,
    fake_unit_of_work_factory,
)
from tests.unit.architecture.conftest import ArchitectureEntryFactory

from core.security.clock import Clock
from modules.architecture.application.commands.architecture_entry_commands import (
    ArchitectureRelatedEntryCommand,
    ArchitectureTechnologyCommand,
    ArchiveArchitectureEntryCommand,
    CreateArchitectureEntryCommand,
    DeleteArchitectureEntryCommand,
    PublishArchitectureEntryCommand,
    UpdateArchitectureEntryCommand,
)
from modules.architecture.application.exceptions.architecture_application_errors import (
    ArchitectureEntryNotFoundError,
    InvalidArchitectureEntryOperationError,
    MediaReferenceNotFoundError,
    RelatedArchitectureEntryReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.architecture.application.queries.architecture_entry_queries import (
    GetArchitectureEntryQuery,
    ListArchitectureEntriesQuery,
)
from modules.architecture.application.use_cases.archive_architecture_entry_use_case import (
    ArchiveArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.architecture_entry_query_use_cases import (
    GetArchitectureEntryUseCase,
    ListArchitectureEntriesUseCase,
)
from modules.architecture.application.use_cases.create_architecture_entry_use_case import (
    CreateArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.delete_architecture_entry_use_case import (
    DeleteArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.publish_architecture_entry_use_case import (
    PublishArchitectureEntryUseCase,
)
from modules.architecture.application.use_cases.update_architecture_entry_use_case import (
    UpdateArchitectureEntryUseCase,
)
from modules.architecture.domain.events.architecture_events import (
    ArchitectureEntryArchivedEvent,
    ArchitectureEntryPublishedEvent,
)
from modules.architecture.domain.exceptions.architecture_errors import (
    DuplicateArchitectureEntrySlugError,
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
    entry_repository: FakeArchitectureEntryRepository,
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
async def test_create_architecture_entry_persists_draft(
    fixed_clock: FixedClock,
) -> None:
    entry_repository = FakeArchitectureEntryRepository()
    use_case = CreateArchitectureEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=entry_repository,
            fixed_clock=fixed_clock,
        )
    )

    result = await use_case.execute(
        CreateArchitectureEntryCommand(
            title="System Design",
            summary="Summary",
            content="Detailed architecture content.",
            actor_id=uuid4(),
            slug="system-design",
        )
    )

    assert result.publication_status == PublicationStatus.DRAFT
    assert len(entry_repository.saved) == 1


@pytest.mark.asyncio
async def test_create_architecture_entry_rejects_missing_media(
    fixed_clock: FixedClock,
) -> None:
    media_id = uuid4()
    use_case = CreateArchitectureEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=FakeArchitectureEntryRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(MediaReferenceNotFoundError):
        await use_case.execute(
            CreateArchitectureEntryCommand(
                title="System Design",
                summary="Summary",
                content="Content",
                actor_id=uuid4(),
                cover_media_id=media_id,
            )
        )


@pytest.mark.asyncio
async def test_create_architecture_entry_rejects_missing_technology(
    fixed_clock: FixedClock,
) -> None:
    technology_id = uuid4()
    use_case = CreateArchitectureEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=FakeArchitectureEntryRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(TechnologyReferenceNotFoundError):
        await use_case.execute(
            CreateArchitectureEntryCommand(
                title="System Design",
                summary="Summary",
                content="Content",
                actor_id=uuid4(),
                technologies=[
                    ArchitectureTechnologyCommand(
                        technology_id=technology_id,
                        display_order=0,
                    )
                ],
            )
        )


@pytest.mark.asyncio
async def test_create_architecture_entry_rejects_missing_related_entry(
    fixed_clock: FixedClock,
) -> None:
    related_id = uuid4()
    use_case = CreateArchitectureEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=FakeArchitectureEntryRepository(),
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(RelatedArchitectureEntryReferenceNotFoundError):
        await use_case.execute(
            CreateArchitectureEntryCommand(
                title="System Design",
                summary="Summary",
                content="Content",
                actor_id=uuid4(),
                related_entries=[
                    ArchitectureRelatedEntryCommand(
                        related_entry_id=related_id,
                        display_order=0,
                    )
                ],
            )
        )


@pytest.mark.asyncio
async def test_create_architecture_entry_maps_duplicate_slug(
    fixed_clock: FixedClock,
) -> None:
    existing = ArchitectureEntryFactory.create_draft(slug="duplicate-slug")
    repository = FakeArchitectureEntryRepository(entries={existing.id: existing})
    use_case = CreateArchitectureEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=repository,
            fixed_clock=fixed_clock,
        )
    )

    with pytest.raises(DuplicateArchitectureEntrySlugError):
        await use_case.execute(
            CreateArchitectureEntryCommand(
                title="Another Entry",
                summary="Summary",
                content="Content",
                actor_id=uuid4(),
                slug="duplicate-slug",
            )
        )


@pytest.mark.asyncio
async def test_publish_architecture_entry_dispatches_event(
    fixed_clock: FixedClock,
) -> None:
    entry = ArchitectureEntryFactory.create_draft()
    repository = FakeArchitectureEntryRepository(entries={entry.id: entry})
    dispatcher = FakeEventDispatcher()
    use_case = PublishArchitectureEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(repository),
        event_dispatcher=dispatcher,
        media_publication_port=FakeMediaPublicationPort(),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        PublishArchitectureEntryCommand(
            architecture_entry_id=entry.id,
            actor_id=uuid4(),
        )
    )

    assert result.publication_status == PublicationStatus.PUBLISHED
    assert len(dispatcher.events) == 1
    assert isinstance(dispatcher.events[0], ArchitectureEntryPublishedEvent)


@pytest.mark.asyncio
async def test_archive_architecture_entry_dispatches_event(
    fixed_clock: FixedClock,
) -> None:
    entry = ArchitectureEntryFactory.create_published()
    repository = FakeArchitectureEntryRepository(entries={entry.id: entry})
    dispatcher = FakeEventDispatcher()
    use_case = ArchiveArchitectureEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(repository),
        event_dispatcher=dispatcher,
        clock=fixed_clock,
    )

    result = await use_case.execute(
        ArchiveArchitectureEntryCommand(
            architecture_entry_id=entry.id,
            actor_id=uuid4(),
        )
    )

    assert result.publication_status == PublicationStatus.ARCHIVED
    assert isinstance(dispatcher.events[0], ArchitectureEntryArchivedEvent)


@pytest.mark.asyncio
async def test_publish_archived_architecture_entry(
    fixed_clock: FixedClock,
) -> None:
    entry = ArchitectureEntryFactory.create_published(
        publication_status=PublicationStatus.ARCHIVED
    )
    repository = FakeArchitectureEntryRepository(entries={entry.id: entry})
    use_case = PublishArchitectureEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(repository),
        event_dispatcher=FakeEventDispatcher(),
        media_publication_port=FakeMediaPublicationPort(),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        PublishArchitectureEntryCommand(
            architecture_entry_id=entry.id,
            actor_id=uuid4(),
        )
    )

    assert result.publication_status == PublicationStatus.PUBLISHED


@pytest.mark.asyncio
async def test_update_architecture_entry_rejects_featured_on_draft(
    fixed_clock: FixedClock,
) -> None:
    entry = ArchitectureEntryFactory.create_draft()
    repository = FakeArchitectureEntryRepository(entries={entry.id: entry})
    use_case = UpdateArchitectureEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=repository,
            fixed_clock=fixed_clock,
        ),
        media_publication_port=FakeMediaPublicationPort(),
    )

    with pytest.raises(InvalidArchitectureEntryOperationError, match="Featured"):
        await use_case.execute(
            UpdateArchitectureEntryCommand(
                architecture_entry_id=entry.id,
                title=entry.title,
                summary=entry.summary,
                content=entry.content,
                is_featured=True,
                actor_id=uuid4(),
                slug=entry.slug,
            )
        )


@pytest.mark.asyncio
async def test_delete_architecture_entry_soft_deletes(
    fixed_clock: FixedClock,
) -> None:
    entry = ArchitectureEntryFactory.create_draft()
    repository = FakeArchitectureEntryRepository(entries={entry.id: entry})
    use_case = DeleteArchitectureEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(repository),
        clock=fixed_clock,
    )

    await use_case.execute(
        DeleteArchitectureEntryCommand(
            architecture_entry_id=entry.id,
            actor_id=uuid4(),
        )
    )

    assert repository.saved[entry.id].is_deleted is True


@pytest.mark.asyncio
async def test_get_architecture_entry_raises_not_found() -> None:
    use_case = GetArchitectureEntryUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(
            FakeArchitectureEntryRepository()
        ),
    )

    with pytest.raises(ArchitectureEntryNotFoundError):
        await use_case.execute(
            GetArchitectureEntryQuery(architecture_entry_id=uuid4())
        )


@pytest.mark.asyncio
async def test_list_architecture_entries_returns_paginated_results() -> None:
    entry = ArchitectureEntryFactory.create_draft()
    repository = FakeArchitectureEntryRepository(entries={entry.id: entry})
    use_case = ListArchitectureEntriesUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_entry_repository_factory(repository),
    )

    result = await use_case.execute(ListArchitectureEntriesQuery(page=1, page_size=20))

    assert result.total == 1
    assert result.items[0].slug == entry.slug


@pytest.mark.asyncio
async def test_create_architecture_entry_with_valid_references(
    fixed_clock: FixedClock,
) -> None:
    related = ArchitectureEntryFactory.create_draft(slug="related-entry")
    technology_id = uuid4()
    media_id = uuid4()
    entry_repository = FakeArchitectureEntryRepository(entries={related.id: related})
    use_case = CreateArchitectureEntryUseCase(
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
        CreateArchitectureEntryCommand(
            title="System Design",
            summary="Summary",
            content="Content",
            actor_id=uuid4(),
            cover_media_id=media_id,
            technologies=[
                ArchitectureTechnologyCommand(
                    technology_id=technology_id,
                    display_order=0,
                )
            ],
            related_entries=[
                ArchitectureRelatedEntryCommand(
                    related_entry_id=related.id,
                    display_order=0,
                )
            ],
        )
    )

    assert len(result.technologies) == 1
    assert len(result.related_entries) == 1


@pytest.mark.asyncio
async def test_update_architecture_entry_persists_changes(
    fixed_clock: FixedClock,
) -> None:
    entry = ArchitectureEntryFactory.create_published()
    repository = FakeArchitectureEntryRepository(entries={entry.id: entry})
    use_case = UpdateArchitectureEntryUseCase(
        **_entry_use_case_dependencies(
            entry_repository=repository,
            fixed_clock=fixed_clock,
        ),
        media_publication_port=FakeMediaPublicationPort(),
    )

    result = await use_case.execute(
        UpdateArchitectureEntryCommand(
            architecture_entry_id=entry.id,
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
