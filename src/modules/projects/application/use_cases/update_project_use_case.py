from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.events.event_dispatcher import EventDispatcher
from core.security.clock import Clock, SystemClock
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.media.application.contracts.media_publication_port import (
    MediaPublicationPort,
)
from modules.media.application.publish_referenced_media import (
    publish_project_media_for_published_content,
)
from modules.projects.application.commands.project_commands import UpdateProjectCommand
from modules.projects.application.dto.project_results import ProjectResult
from modules.projects.application.exceptions.project_application_errors import (
    InvalidProjectOperationError,
    ProjectNotFoundError,
)
from modules.projects.application.mappers.project_application_mapper import (
    ProjectApplicationMapper,
)
from modules.projects.application.slug_resolution import resolve_project_slug
from modules.projects.application.use_cases.reference_validation import (
    validate_project_references,
)
from modules.projects.domain.events.project_events import ProjectFeaturedEvent
from modules.projects.domain.exceptions.project_errors import (
    InvalidProjectError,
    ProjectAlreadyDeletedError,
)
from modules.projects.domain.repositories.project_repository import ProjectRepository
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)
from shared.domain.contracts.slug_service import SlugService
from shared.domain.enums.publication_status import PublicationStatus
from shared.domain.services.default_slug_service import DefaultSlugService

RepositoryFactory = Callable[[object], ProjectRepository]


class UpdateProjectUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        media_asset_existence_port: MediaAssetExistencePort,
        technology_existence_port: TechnologyExistencePort,
        event_dispatcher: EventDispatcher,
        media_publication_port: MediaPublicationPort,
        slug_service: SlugService | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._media_asset_existence_port = media_asset_existence_port
        self._technology_existence_port = technology_existence_port
        self._event_dispatcher = event_dispatcher
        self._media_publication_port = media_publication_port
        self._slug_service = slug_service or DefaultSlugService()
        self._clock = clock or SystemClock()

    async def execute(self, command: UpdateProjectCommand) -> ProjectResult:
        slug = resolve_project_slug(
            title=command.title,
            slug=command.slug,
            slug_service=self._slug_service,
        )

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            project = await repository.get_by_id(command.project_id)
            if project is None:
                raise ProjectNotFoundError(
                    f"Project not found: {command.project_id!r}."
                )

            was_featured = project.is_featured

            await validate_project_references(
                project_id=project.id,
                cover_media_id=command.cover_media_id,
                gallery_media=command.gallery_media,
                technologies=command.technologies,
                related_projects=command.related_projects,
                media_asset_existence_port=self._media_asset_existence_port,
                technology_existence_port=self._technology_existence_port,
                project_repository=repository,
            )

            now = self._clock.now()
            try:
                project.update(
                    title=command.title,
                    slug=slug.value,
                    summary=command.summary,
                    description=command.description,
                    project_type=command.project_type,
                    is_featured=command.is_featured,
                    updated_by=command.actor_id,
                    updated_at=now,
                    publish_at=command.publish_at,
                    seo_meta=ProjectApplicationMapper.resolve_seo_meta(command.seo_meta),
                    cover_media_id=command.cover_media_id,
                    links=ProjectApplicationMapper.to_link_commands(command.links),
                    metrics=ProjectApplicationMapper.to_metric_commands(command.metrics),
                    gallery_media=ProjectApplicationMapper.to_gallery_media_links(
                        command.gallery_media
                    ),
                    snapshot=ProjectApplicationMapper.to_snapshot_commands(
                        command.snapshot
                    ),
                    challenge=command.challenge,
                    solution=command.solution,
                    outcome=command.outcome,
                    architecture_notes=command.architecture_notes,
                    technologies=ProjectApplicationMapper.to_technology_links(
                        command.technologies
                    ),
                    related_projects=ProjectApplicationMapper.to_related_project_links(
                        command.related_projects
                    ),
                )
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

        if (
            not was_featured
            and project.is_featured
            and project.publication_status == PublicationStatus.PUBLISHED
        ):
            await self._event_dispatcher.dispatch(
                ProjectFeaturedEvent(project_id=project.id, slug=project.slug)
            )

        return ProjectApplicationMapper.to_project_result(project)
