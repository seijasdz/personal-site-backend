from abc import ABC, abstractmethod
from uuid import UUID

from core.database.pagination import PageRequest, PaginatedResult
from modules.blog.domain.entities.blog_tag import BlogTag


class BlogTagRepository(ABC):
    @abstractmethod
    async def get_by_id(self, tag_id: UUID) -> BlogTag | None: ...

    @abstractmethod
    async def get_by_slug(self, slug: str) -> BlogTag | None: ...

    @abstractmethod
    async def list_tags(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[BlogTag]: ...

    @abstractmethod
    async def save(self, tag: BlogTag) -> None: ...

    @abstractmethod
    async def delete(self, tag_id: UUID) -> None: ...
