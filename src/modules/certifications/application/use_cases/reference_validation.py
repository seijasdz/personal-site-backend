from uuid import UUID

from modules.certifications.application.commands.certification_commands import (
    CertificationTechnologyCommand,
)
from modules.certifications.application.exceptions.certification_application_errors import (  # noqa: E501
    MediaReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)


async def validate_certification_references(
    *,
    badge_media_id: UUID | None,
    technologies: list[CertificationTechnologyCommand] | None,
    media_asset_existence_port: MediaAssetExistencePort,
    technology_existence_port: TechnologyExistencePort,
) -> None:
    if badge_media_id is not None:
        if not await media_asset_existence_port.exists(badge_media_id):
            raise MediaReferenceNotFoundError("Referenced media asset was not found.")

    for link in technologies or []:
        if not await technology_existence_port.exists(link.technology_id):
            raise TechnologyReferenceNotFoundError(
                f"Referenced technology was not found: {link.technology_id!r}."
            )
