from abc import ABC, abstractmethod
from uuid import UUID


class MediaPublicationPort(ABC):
    @abstractmethod
    async def publish_referenced_media_in_session(
        self,
        session: object,
        media_id: UUID | None,
    ) -> None: ...
