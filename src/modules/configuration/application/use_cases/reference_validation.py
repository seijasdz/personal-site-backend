from uuid import UUID

from modules.configuration.application.exceptions.configuration_application_errors import (  # noqa: E501
    MediaReferenceNotFoundError,
)
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)


async def validate_optional_media_reference(
    *,
    media_id: UUID | None,
    media_asset_existence_port: MediaAssetExistencePort,
) -> None:
    if media_id is None:
        return
    if not await media_asset_existence_port.exists(media_id):
        raise MediaReferenceNotFoundError("Referenced media asset was not found.")


async def validate_site_settings_media_references(
    *,
    logo_media_id: UUID | None,
    site_owner_media_id: UUID | None,
    media_asset_existence_port: MediaAssetExistencePort,
) -> None:
    await validate_optional_media_reference(
        media_id=logo_media_id,
        media_asset_existence_port=media_asset_existence_port,
    )
    await validate_optional_media_reference(
        media_id=site_owner_media_id,
        media_asset_existence_port=media_asset_existence_port,
    )
