from uuid import UUID

from modules.configuration.application.exceptions.configuration_application_errors import (  # noqa: E501
    MediaReferenceNotFoundError,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)


async def validate_logo_media_reference(
    *,
    logo_media_id: UUID | None,
    media_asset_existence_port: MediaAssetExistencePort,
) -> None:
    if logo_media_id is None:
        return
    if not await media_asset_existence_port.exists(logo_media_id):
        raise MediaReferenceNotFoundError("Referenced media asset was not found.")
