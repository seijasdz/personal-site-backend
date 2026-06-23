from __future__ import annotations

from collections.abc import Callable

from core.database.unit_of_work import UnitOfWork
from core.security.clock import Clock, SystemClock
from core.uuid7 import uuid7
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.projects.application.commands.project_commands import CreateProjectCommand
from modules.projects.application.dto.project_results import ProjectResult
from modules.projects.application.exceptions.project_application_errors import (
    InvalidProjectOperationError,
)
from modules.projects.application.mappers.project_application_mapper import (
    ProjectApplicationMapper,
)
from modules.projects.application.slug_resolution import resolve_project_slug
from modules.projects.application.use_cases.reference_validation import (
    validate_project_references,
)
from modules.projects.domain.entities.project import Project
from modules.projects.domain.exceptions.project_errors import InvalidProjectError
from modules.projects.domain.repositories.project_repository import ProjectRepository
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)
from shared.domain.contracts.slug_service import SlugService
from shared.domain.services.default_slug_service import DefaultSlugService

RepositoryFactory = Callable[[object], ProjectRepository]


class CreateProjectUseCase:
    def __init__(
        self,
        *,
        unit_of_work_factory: Callable[[], UnitOfWork],
        repository_factory: RepositoryFactory,
        media_asset_existence_port: MediaAssetExistencePort,
        technology_existence_port: TechnologyExistencePort,
        slug_service: SlugService | None = None,
        clock: Clock | None = None,
    ) -> None:
        self._unit_of_work_factory = unit_of_work_factory
        self._repository_factory = repository_factory
        self._media_asset_existence_port = media_asset_existence_port
        self._technology_existence_port = technology_existence_port
        self._slug_service = slug_service or DefaultSlugService()
        self._clock = clock or SystemClock()

    async def execute(self, command: CreateProjectCommand) -> ProjectResult:
        slug = resolve_project_slug(
            title=command.title,
            slug=command.slug,
            slug_service=self._slug_service,
        )
        project_id = uuid7()
        now = self._clock.now()

        async with self._unit_of_work_factory() as unit_of_work:
            repository = self._repository_factory(unit_of_work.session)
            await validate_project_references(
                project_id=project_id,
                cover_media_id=command.cover_media_id,
                gallery_media=command.gallery_media,
                technologies=command.technologies,
                related_projects=command.related_projects,
                media_asset_existence_port=self._media_asset_existence_port,
                technology_existence_port=self._technology_existence_port,
                project_repository=repository,
            )

            try:
                project = Project.create(
                    id=project_id,
                    title=command.title,
                    slug=slug.value,
                    summary=command.summary,
                    description=command.description,
                    project_type=command.project_type,
                    created_by=command.actor_id,
                    created_at=now,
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
            except InvalidProjectError as error:
                raise InvalidProjectOperationError(str(error)) from error

            await repository.save(project)
            await unit_of_work.commit()

        return ProjectApplicationMapper.to_project_result(project)
