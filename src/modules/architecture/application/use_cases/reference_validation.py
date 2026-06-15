from uuid import UUID

from modules.architecture.application.commands.architecture_entry_commands import (
    ArchitectureRelatedEntryCommand,
    ArchitectureTechnologyCommand,
)
from modules.architecture.application.exceptions.architecture_application_errors import (  # noqa: E501
    MediaReferenceNotFoundError,
    RelatedArchitectureEntryReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.architecture.domain.repositories.architecture_entry_repository import (
    ArchitectureEntryRepository,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)


async def validate_architecture_entry_references(
    *,
    architecture_entry_id: UUID,
    cover_media_id: UUID | None,
    technologies: list[ArchitectureTechnologyCommand] | None,
    related_entries: list[ArchitectureRelatedEntryCommand] | None,
    architecture_entry_repository: ArchitectureEntryRepository,
    media_asset_existence_port: MediaAssetExistencePort,
    technology_existence_port: TechnologyExistencePort,
) -> None:
    if cover_media_id is not None:
        if not await media_asset_existence_port.exists(cover_media_id):
            raise MediaReferenceNotFoundError("Referenced media asset was not found.")

    for link in technologies or []:
        if not await technology_existence_port.exists(link.technology_id):
            raise TechnologyReferenceNotFoundError(
                f"Referenced technology was not found: {link.technology_id!r}."
            )

    for link in related_entries or []:
        if link.related_entry_id == architecture_entry_id:
            raise RelatedArchitectureEntryReferenceNotFoundError(
                "An architecture entry cannot reference itself as related."
            )
        if not await architecture_entry_repository.exists(link.related_entry_id):
            raise RelatedArchitectureEntryReferenceNotFoundError(
                "Referenced related architecture entry was not found: "
                f"{link.related_entry_id!r}."
            )
