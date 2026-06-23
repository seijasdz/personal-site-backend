from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.events.event_dispatcher import EventDispatcher
from core.security.clock import Clock, SystemClock
from modules.media.application.contracts.media_publication_port import (
    MediaPublicationPort,
)
from modules.media.application.publish_referenced_media import (
    publish_project_media_for_published_content,
)
from modules.projects.application.commands.project_commands import PublishProjectCommand
from modules.projects.application.dto.project_results import ProjectResult
from modules.projects.application.exceptions.project_application_errors import (
    InvalidProjectOperationError,
    ProjectNotFoundError,
)
from modules.projects.application.mappers.project_application_mapper import (
    ProjectApplicationMapper,
)
from modules.projects.domain.events.project_events import ProjectPublishedEvent
from modules.projects.domain.exceptions.project_errors import (
    InvalidProjectError,
    ProjectAlreadyDeletedError,
)
from modules.projects.domain.repositories.project_repository import ProjectRepository

RepositoryFactory = Callable[[object], ProjectRepository]


class PublishProjectUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        event_dispatcher: EventDispatcher,
        media_publication_port: MediaPublicationPort,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._event_dispatcher = event_dispatcher
        self._media_publication_port = media_publication_port
        self._clock = clock or SystemClock()

    async def execute(self, command: PublishProjectCommand) -> ProjectResult:
        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            project = await repository.get_by_id(command.project_id)
            if project is None:
                raise ProjectNotFoundError(
                    f"Project not found: {command.project_id!r}."
                )

            now = self._clock.now()
            try:
                project.publish(updated_by=command.actor_id, updated_at=now)
            except (InvalidProjectError, ProjectAlreadyDeletedError) as error:
                raise InvalidProjectOperationError(str(error)) from error

            await repository.save(project)
            await publish_project_media_for_published_content(
                media_publication_port=self._media_publication_port,
                session=unit_of_work.session,
                cover_media_id=project.cover_media_id,
                gallery_media_ids=[
                    link.media_id for link in project.gallery_media
                ],
                publication_status=project.publication_status,
            )
            await unit_of_work.commit()

        await self._event_dispatcher.dispatch(
            ProjectPublishedEvent(project_id=project.id, slug=project.slug)
        )

        return ProjectApplicationMapper.to_project_result(project)
