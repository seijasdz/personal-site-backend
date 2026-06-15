from abc import ABC, abstractmethod
from uuid import UUID

from core.database.pagination import PageRequest, PaginatedResult
from modules.blog.domain.entities.blog_category import BlogCategory


class BlogCategoryRepository(ABC):
    @abstractmethod
    async def get_by_id(self, category_id: UUID) -> BlogCategory | None: ...

    @abstractmethod
    async def get_by_slug(self, slug: str) -> BlogCategory | None: ...

    @abstractmethod
    async def list_categories(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[BlogCategory]: ...

    @abstractmethod
    async def save(self, category: BlogCategory) -> None: ...

    @abstractmethod
    async def delete(self, category_id: UUID) -> None: ...
