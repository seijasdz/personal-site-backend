from uuid import UUID

from modules.experience.application.commands.experience_commands import (
    ExperienceTechnologyCommand,
)
from modules.experience.application.exceptions.experience_application_errors import (
    MediaReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)


async def validate_experience_references(
    *,
    logo_media_id: UUID | None,
    technologies: list[ExperienceTechnologyCommand] | None,
    media_asset_existence_port: MediaAssetExistencePort,
    technology_existence_port: TechnologyExistencePort,
) -> None:
    if logo_media_id is not None:
        if not await media_asset_existence_port.exists(logo_media_id):
            raise MediaReferenceNotFoundError("Referenced media asset was not found.")

    for link in technologies or []:
        if not await technology_existence_port.exists(link.technology_id):
            raise TechnologyReferenceNotFoundError(
                f"Referenced technology was not found: {link.technology_id!r}."
            )
