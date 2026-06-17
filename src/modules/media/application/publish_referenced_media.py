from uuid import UUID

from modules.media.application.contracts.media_publication_port import (
    MediaPublicationPort,
)
from shared.domain.enums.publication_status import PublicationStatus


async def publish_cover_media_for_published_content(
    *,
    media_publication_port: MediaPublicationPort,
    session: object,
    cover_media_id: UUID | None,
    publication_status: PublicationStatus,
) -> None:
    if publication_status != PublicationStatus.PUBLISHED:
        return

    await media_publication_port.publish_referenced_media_in_session(
        session,
        cover_media_id,
    )
