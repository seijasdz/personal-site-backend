from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from tests.unit.media.application.fakes import FakeMediaPublicationPort
from tests.unit.projects.application.fakes import (
    FakeEventDispatcher,
    FakeMediaAssetExistencePort,
    FakeProjectRepository,
    FakeTechnologyExistencePort,
    FakeUnitOfWork,
    fake_repository_factory,
    fake_unit_of_work_factory,
)
from tests.unit.projects.conftest import ProjectFactory

from core.security.clock import Clock
from modules.projects.application.commands.project_commands import (
    ArchiveProjectCommand,
    CreateProjectCommand,
    DeleteProjectCommand,
    ProjectRelatedProjectCommand,
    ProjectTechnologyCommand,
    PublishProjectCommand,
    UpdateProjectCommand,
)
from modules.projects.application.exceptions.project_application_errors import (  # noqa: E501
    InvalidProjectOperationError,
    MediaReferenceNotFoundError,
    ProjectNotFoundError,
    RelatedProjectReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.projects.application.queries.project_queries import GetProjectQuery
from modules.projects.application.use_cases.archive_project_use_case import (
    ArchiveProjectUseCase,
)
from modules.projects.application.use_cases.create_project_use_case import (
    CreateProjectUseCase,
)
from modules.projects.application.use_cases.delete_project_use_case import (
    DeleteProjectUseCase,
)
from modules.projects.application.use_cases.project_query_use_cases import (
    GetProjectUseCase,
    ListProjectsQuery,
    ListProjectsUseCase,
)
from modules.projects.application.use_cases.publish_project_use_case import (
    PublishProjectUseCase,
)
from modules.projects.application.use_cases.update_project_use_case import (
    UpdateProjectUseCase,
)
from modules.projects.domain.events.project_events import (
    ProjectArchivedEvent,
    ProjectFeaturedEvent,
    ProjectPublishedEvent,
)
from modules.projects.domain.exceptions.project_errors import DuplicateProjectSlugError
from shared.domain.enums.project_type import ProjectType
from shared.domain.enums.publication_status import PublicationStatus


class FixedClock(Clock):
    def __init__(self, now: datetime) -> None:
        self._now = now

    def now(self) -> datetime:
        return self._now


@pytest.fixture
def fixed_clock() -> FixedClock:
    return FixedClock(datetime(2026, 1, 1, tzinfo=UTC))


@pytest.mark.asyncio
async def test_create_project_persists_draft(fixed_clock: FixedClock) -> None:
    repository = FakeProjectRepository()
    use_case = CreateProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    result = await use_case.execute(
        CreateProjectCommand(
            title="Portfolio Platform",
            summary="Summary",
            description="Description",
            project_type=ProjectType.PROFESSIONAL,
            actor_id=uuid4(),
            slug="portfolio-platform",
        )
    )

    assert result.publication_status == PublicationStatus.DRAFT
    assert len(repository.saved) == 1


@pytest.mark.asyncio
async def test_create_project_rejects_missing_media(fixed_clock: FixedClock) -> None:
    media_id = uuid4()
    use_case = CreateProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeProjectRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    with pytest.raises(MediaReferenceNotFoundError):
        await use_case.execute(
            CreateProjectCommand(
                title="Portfolio Platform",
                summary="Summary",
                description="Description",
                project_type=ProjectType.PROFESSIONAL,
                actor_id=uuid4(),
                cover_media_id=media_id,
            )
        )


@pytest.mark.asyncio
async def test_create_project_rejects_missing_technology(
    fixed_clock: FixedClock,
) -> None:
    technology_id = uuid4()
    use_case = CreateProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeProjectRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    with pytest.raises(TechnologyReferenceNotFoundError):
        await use_case.execute(
            CreateProjectCommand(
                title="Portfolio Platform",
                summary="Summary",
                description="Description",
                project_type=ProjectType.PROFESSIONAL,
                actor_id=uuid4(),
                technologies=[
                    ProjectTechnologyCommand(
                        technology_id=technology_id,
                        display_order=0,
                    )
                ],
            )
        )


@pytest.mark.asyncio
async def test_create_project_rejects_missing_related_project(
    fixed_clock: FixedClock,
) -> None:
    related_id = uuid4()
    use_case = CreateProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeProjectRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    with pytest.raises(RelatedProjectReferenceNotFoundError):
        await use_case.execute(
            CreateProjectCommand(
                title="Portfolio Platform",
                summary="Summary",
                description="Description",
                project_type=ProjectType.PROFESSIONAL,
                actor_id=uuid4(),
                related_projects=[
                    ProjectRelatedProjectCommand(
                        related_project_id=related_id,
                        display_order=0,
                    )
                ],
            )
        )


@pytest.mark.asyncio
async def test_create_project_maps_duplicate_slug(fixed_clock: FixedClock) -> None:
    repository = FakeProjectRepository()
    repository.fail_save = False
    existing = ProjectFactory.create_draft(slug="duplicate-slug")
    repository.saved[existing.id] = existing

    use_case = CreateProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    with pytest.raises(DuplicateProjectSlugError):
        await use_case.execute(
            CreateProjectCommand(
                title="Another Project",
                summary="Summary",
                description="Description",
                project_type=ProjectType.PERSONAL,
                actor_id=uuid4(),
                slug="duplicate-slug",
            )
        )


@pytest.mark.asyncio
async def test_publish_project_dispatches_event(fixed_clock: FixedClock) -> None:
    project = ProjectFactory.create_draft()
    repository = FakeProjectRepository(projects={project.id: project})
    dispatcher = FakeEventDispatcher()
    media_publication_port = FakeMediaPublicationPort()
    use_case = PublishProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        event_dispatcher=dispatcher,
        media_publication_port=media_publication_port,
        clock=fixed_clock,
    )

    result = await use_case.execute(
        PublishProjectCommand(project_id=project.id, actor_id=uuid4())
    )

    assert result.publication_status == PublicationStatus.PUBLISHED
    assert len(dispatcher.events) == 1
    assert isinstance(dispatcher.events[0], ProjectPublishedEvent)


@pytest.mark.asyncio
async def test_publish_project_publishes_cover_media(fixed_clock: FixedClock) -> None:
    cover_media_id = uuid4()
    project = ProjectFactory.create_draft(cover_media_id=cover_media_id)
    repository = FakeProjectRepository(projects={project.id: project})
    media_publication_port = FakeMediaPublicationPort()
    use_case = PublishProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        event_dispatcher=FakeEventDispatcher(),
        media_publication_port=media_publication_port,
        clock=fixed_clock,
    )

    await use_case.execute(
        PublishProjectCommand(project_id=project.id, actor_id=uuid4())
    )

    assert media_publication_port.published_media_ids == [cover_media_id]


@pytest.mark.asyncio
async def test_publish_project_publishes_gallery_media(fixed_clock: FixedClock) -> None:
    from modules.projects.domain.value_objects.project_gallery_media_link import (
        ProjectGalleryMediaLink,
    )

    cover_media_id = uuid4()
    gallery_media_id = uuid4()
    project = ProjectFactory.create_draft(
        cover_media_id=cover_media_id,
        gallery_media=[
            ProjectGalleryMediaLink(media_id=gallery_media_id, display_order=0),
        ],
    )
    repository = FakeProjectRepository(projects={project.id: project})
    media_publication_port = FakeMediaPublicationPort()
    use_case = PublishProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        event_dispatcher=FakeEventDispatcher(),
        media_publication_port=media_publication_port,
        clock=fixed_clock,
    )

    await use_case.execute(
        PublishProjectCommand(project_id=project.id, actor_id=uuid4())
    )

    assert media_publication_port.published_media_ids == [
        cover_media_id,
        gallery_media_id,
    ]


@pytest.mark.asyncio
async def test_archive_project_dispatches_event(fixed_clock: FixedClock) -> None:
    project = ProjectFactory.create_published()
    repository = FakeProjectRepository(projects={project.id: project})
    dispatcher = FakeEventDispatcher()
    use_case = ArchiveProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        event_dispatcher=dispatcher,
        clock=fixed_clock,
    )

    result = await use_case.execute(
        ArchiveProjectCommand(project_id=project.id, actor_id=uuid4())
    )

    assert result.publication_status == PublicationStatus.ARCHIVED
    assert isinstance(dispatcher.events[0], ProjectArchivedEvent)


@pytest.mark.asyncio
async def test_update_project_featured_dispatches_event(
    fixed_clock: FixedClock,
) -> None:
    project = ProjectFactory.create_published()
    repository = FakeProjectRepository(projects={project.id: project})
    dispatcher = FakeEventDispatcher()
    use_case = UpdateProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        event_dispatcher=dispatcher,
        media_publication_port=FakeMediaPublicationPort(),
        clock=fixed_clock,
    )

    await use_case.execute(
        UpdateProjectCommand(
            project_id=project.id,
            title=project.title,
            summary=project.summary,
            description=project.description,
            project_type=project.project_type,
            is_featured=True,
            actor_id=uuid4(),
            slug=project.slug,
        )
    )

    assert isinstance(dispatcher.events[0], ProjectFeaturedEvent)


@pytest.mark.asyncio
async def test_update_project_rejects_featured_on_draft(
    fixed_clock: FixedClock,
) -> None:
    project = ProjectFactory.create_draft()
    repository = FakeProjectRepository(projects={project.id: project})
    use_case = UpdateProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        event_dispatcher=FakeEventDispatcher(),
        media_publication_port=FakeMediaPublicationPort(),
        clock=fixed_clock,
    )

    with pytest.raises(InvalidProjectOperationError, match="Featured"):
        await use_case.execute(
            UpdateProjectCommand(
                project_id=project.id,
                title=project.title,
                summary=project.summary,
                description=project.description,
                project_type=project.project_type,
                is_featured=True,
                actor_id=uuid4(),
                slug=project.slug,
            )
        )


@pytest.mark.asyncio
async def test_delete_project_soft_deletes(fixed_clock: FixedClock) -> None:
    project = ProjectFactory.create_draft()
    repository = FakeProjectRepository(projects={project.id: project})
    use_case = DeleteProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
        clock=fixed_clock,
    )

    await use_case.execute(
        DeleteProjectCommand(project_id=project.id, actor_id=uuid4())
    )

    assert repository.saved[project.id].is_deleted is True


@pytest.mark.asyncio
async def test_get_project_raises_not_found() -> None:
    use_case = GetProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeProjectRepository()),
    )

    with pytest.raises(ProjectNotFoundError):
        await use_case.execute(GetProjectQuery(project_id=uuid4()))


@pytest.mark.asyncio
async def test_list_projects_returns_paginated_results() -> None:
    project = ProjectFactory.create_draft()
    repository = FakeProjectRepository(projects={project.id: project})
    use_case = ListProjectsUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(repository),
    )

    result = await use_case.execute(ListProjectsQuery(page=1, page_size=20))

    assert result.total == 1
    assert result.items[0].slug == project.slug


@pytest.mark.asyncio
async def test_create_project_rejects_past_publish_at(fixed_clock: FixedClock) -> None:
    use_case = CreateProjectUseCase(
        unit_of_work_factory=fake_unit_of_work_factory(FakeUnitOfWork()),
        repository_factory=fake_repository_factory(FakeProjectRepository()),
        media_asset_existence_port=FakeMediaAssetExistencePort(),
        technology_existence_port=FakeTechnologyExistencePort(),
        clock=fixed_clock,
    )

    with pytest.raises(InvalidProjectOperationError, match="publish_at"):
        await use_case.execute(
            CreateProjectCommand(
                title="Portfolio Platform",
                summary="Summary",
                description="Description",
                project_type=ProjectType.PROFESSIONAL,
                actor_id=uuid4(),
                publish_at=fixed_clock.now() - timedelta(minutes=1),
            )
        )
