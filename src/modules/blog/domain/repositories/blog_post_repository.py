from abc import ABC, abstractmethod
from uuid import UUID

from core.database.pagination import PageRequest, PaginatedResult
from modules.blog.domain.entities.blog_post import BlogPost


class BlogPostRepository(ABC):
    @abstractmethod
    async def get_by_id(self, blog_post_id: UUID) -> BlogPost | None: ...

    @abstractmethod
    async def get_by_slug(self, slug: str) -> BlogPost | None: ...

    @abstractmethod
    async def exists(self, blog_post_id: UUID) -> bool: ...

    @abstractmethod
    async def list_blog_posts(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[BlogPost]: ...

    @abstractmethod
    async def save(self, blog_post: BlogPost) -> None: ...
