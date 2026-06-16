from abc import ABC, abstractmethod

from core.database.pagination import PaginatedResult
from modules.search.domain.read_models.search_result import SearchResult
from modules.search.domain.value_objects.search_criteria import SearchCriteria


class SearchRepository(ABC):
    @abstractmethod
    async def search(self, criteria: SearchCriteria) -> PaginatedResult[SearchResult]: ...  # noqa: E501


class ProjectSearchRepository(ABC):
    @abstractmethod
    async def search(self, criteria: SearchCriteria) -> PaginatedResult[SearchResult]: ...  # noqa: E501


class BlogSearchRepository(ABC):
    @abstractmethod
    async def search(self, criteria: SearchCriteria) -> PaginatedResult[SearchResult]: ...  # noqa: E501


class ArchitectureSearchRepository(ABC):
    @abstractmethod
    async def search(self, criteria: SearchCriteria) -> PaginatedResult[SearchResult]: ...  # noqa: E501


class AiShowcaseSearchRepository(ABC):
    @abstractmethod
    async def search(self, criteria: SearchCriteria) -> PaginatedResult[SearchResult]: ...  # noqa: E501
