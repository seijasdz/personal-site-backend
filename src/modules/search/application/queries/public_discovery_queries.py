from dataclasses import dataclass
from uuid import UUID

from modules.search.domain.enums.search_content_type import SearchContentType


@dataclass(frozen=True)
class PublicRelatedContentQuery:
    content_type: SearchContentType
    slug: str
    limit: int = 5
