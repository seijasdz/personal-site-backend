from dataclasses import dataclass
from uuid import UUID

from modules.scheduled_publication.domain.enums.scheduled_content_type import (
    ScheduledContentType,
)


@dataclass(frozen=True)
class DueScheduledContentItem:
    content_id: UUID
    actor_id: UUID
    content_type: ScheduledContentType
