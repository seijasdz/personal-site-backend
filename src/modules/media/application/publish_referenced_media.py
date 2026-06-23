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


async def publish_project_media_for_published_content(
    *,
    media_publication_port: MediaPublicationPort,
    session: object,
    cover_media_id: UUID | None,
    gallery_media_ids: list[UUID],
    publication_status: PublicationStatus,
) -> None:
    if publication_status != PublicationStatus.PUBLISHED:
        return

    published: set[UUID] = set()
    media_ids = [media_id for media_id in [cover_media_id, *gallery_media_ids] if media_id]
    for media_id in media_ids:
        if media_id in published:
            continue
        published.add(media_id)
        await media_publication_port.publish_referenced_media_in_session(
            session,
            media_id,
        )
