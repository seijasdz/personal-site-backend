from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from modules.search.domain.enums.search_content_type import SearchContentType


@dataclass(frozen=True)
class DiscoveryCandidate:
    id: UUID
    content_type: SearchContentType
    title: str
    slug: str
    cover_media_id: UUID | None
    shared_technology_count: int
    is_featured: bool
    updated_at: datetime
