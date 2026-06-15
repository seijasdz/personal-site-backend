from uuid import UUID

from modules.ai.application.commands.ai_showcase_entry_commands import (
    AiShowcaseRelatedEntryCommand,
    AiShowcaseTechnologyCommand,
)
from modules.ai.application.exceptions.ai_showcase_application_errors import (  # noqa: E501
    MediaReferenceNotFoundError,
    RelatedAiShowcaseEntryReferenceNotFoundError,
    TechnologyReferenceNotFoundError,
)
from modules.ai.domain.repositories.ai_showcase_entry_repository import (
    AiShowcaseEntryRepository,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)


async def validate_ai_showcase_entry_references(
    *,
    ai_showcase_entry_id: UUID,
    cover_media_id: UUID | None,
    technologies: list[AiShowcaseTechnologyCommand] | None,
    related_entries: list[AiShowcaseRelatedEntryCommand] | None,
    ai_showcase_entry_repository: AiShowcaseEntryRepository,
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
        if link.related_entry_id == ai_showcase_entry_id:
            raise RelatedAiShowcaseEntryReferenceNotFoundError(
                "An AI showcase entry cannot reference itself as related."
            )
        if not await ai_showcase_entry_repository.exists(link.related_entry_id):
            raise RelatedAiShowcaseEntryReferenceNotFoundError(
                "Referenced related AI showcase entry was not found: "
                f"{link.related_entry_id!r}."
            )
