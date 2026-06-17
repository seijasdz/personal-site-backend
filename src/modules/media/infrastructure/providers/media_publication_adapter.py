from uuid import UUID

from core.security.clock import Clock, SystemClock
from modules.media.application.contracts.media_publication_port import (
    MediaPublicationPort,
)
from modules.media.infrastructure.repositories.sqlalchemy_media_asset_repository import (  # noqa: E501
    SqlAlchemyMediaAssetRepository,
)
from shared.domain.enums.publication_status import PublicationStatus


class MediaPublicationAdapter(MediaPublicationPort):
    def __init__(self, *, clock: Clock | None = None) -> None:
        self._clock = clock or SystemClock()

    async def publish_referenced_media_in_session(
        self,
        session: object,
        media_id: UUID | None,
    ) -> None:
        if media_id is None:
            return

        repository = SqlAlchemyMediaAssetRepository(session)  # type: ignore[arg-type]
        media_asset = await repository.get_by_id(media_id)
        if media_asset is None:
            return
        if media_asset.publication_status == PublicationStatus.PUBLISHED:
            return

        media_asset.publish(updated_at=self._clock.now())
        await repository.save(media_asset)
