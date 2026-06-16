from dataclasses import dataclass

from modules.search.domain.enums.search_content_type import SearchContentType


@dataclass(frozen=True)
class PublicSearchQuery:
    query: str
    page: int = 1
    page_size: int = 20
    content_types: tuple[SearchContentType, ...] | None = None
    featured_only: bool = False
