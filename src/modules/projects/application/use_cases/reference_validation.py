from uuid import UUID

from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.projects.application.commands.project_commands import (
    ProjectGalleryMediaCommand,
    ProjectRelatedProjectCommand,
    ProjectTechnologyCommand,
)
from modules.projects.application.exceptions.project_application_errors import (
    MediaReferenceNotFoundError,
    RelatedProjectReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.projects.domain.repositories.project_repository import ProjectRepository
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)


async def validate_project_references(
    *,
    project_id: UUID,
    cover_media_id: UUID | None,
    gallery_media: list[ProjectGalleryMediaCommand] | None,
    technologies: list[ProjectTechnologyCommand] | None,
    related_projects: list[ProjectRelatedProjectCommand] | None,
    media_asset_existence_port: MediaAssetExistencePort,
    technology_existence_port: TechnologyExistencePort,
    project_repository: ProjectRepository,
) -> None:
    if cover_media_id is not None:
        if not await media_asset_existence_port.exists(cover_media_id):
            raise MediaReferenceNotFoundError("Referenced media asset was not found.")

    for link in gallery_media or []:
        if not await media_asset_existence_port.exists(link.media_id):
            raise MediaReferenceNotFoundError(
                f"Referenced gallery media asset was not found: {link.media_id!r}."
            )

    for link in technologies or []:
        if not await technology_existence_port.exists(link.technology_id):
            raise TechnologyReferenceNotFoundError(
                f"Referenced technology was not found: {link.technology_id!r}."
            )

    for link in related_projects or []:
        if link.related_project_id == project_id:
            raise RelatedProjectReferenceNotFoundError(
                "A project cannot reference itself as related."
            )
        if not await project_repository.exists(link.related_project_id):
            raise RelatedProjectReferenceNotFoundError(
                "Referenced related project was not found: "
                f"{link.related_project_id!r}."
            )
