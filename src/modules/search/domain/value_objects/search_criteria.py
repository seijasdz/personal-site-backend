from dataclasses import dataclass

from core.database.pagination import PageRequest
from modules.search.domain.enums.search_content_type import SearchContentType


@dataclass(frozen=True)
class SearchCriteria:
    query: str
    page_request: PageRequest
    content_types: frozenset[SearchContentType] | None = None
    featured_only: bool = False

    @property
    def normalized_query(self) -> str:
        return self.query.strip()

    def includes_content_type(self, content_type: SearchContentType) -> bool:
        if self.content_types is None:
            return True
        return content_type in self.content_types
