from dataclasses import dataclass

from modules.search.domain.enums.search_content_type import SearchContentType


@dataclass(frozen=True)
class SearchContentQuery:
    query: str
    page: int = 1
    page_size: int = 20
    content_types: tuple[SearchContentType, ...] | None = None
    featured_only: bool = False


@dataclass(frozen=True)
class SearchProjectsQuery:
    query: str
    page: int = 1
    page_size: int = 20
    featured_only: bool = False


@dataclass(frozen=True)
class SearchBlogQuery:
    query: str
    page: int = 1
    page_size: int = 20
    featured_only: bool = False


@dataclass(frozen=True)
class SearchArchitectureQuery:
    query: str
    page: int = 1
    page_size: int = 20
    featured_only: bool = False


@dataclass(frozen=True)
class SearchAiShowcaseQuery:
    query: str
    page: int = 1
    page_size: int = 20
    featured_only: bool = False
