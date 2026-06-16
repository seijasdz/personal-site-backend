from abc import ABC, abstractmethod

from core.database.pagination import PageRequest, PaginatedResult
from modules.blog.domain.read_models.public_blog_post_read_models import (
    PublicBlogPostDetailReadModel,
    PublicBlogPostListFilters,
    PublicBlogPostListItemReadModel,
)


class PublicBlogPostReadRepository(ABC):
    @abstractmethod
    async def get_published_by_slug(
        self,
        slug: str,
    ) -> PublicBlogPostDetailReadModel | None: ...

    @abstractmethod
    async def list_published(
        self,
        page_request: PageRequest,
        filters: PublicBlogPostListFilters,
    ) -> PaginatedResult[PublicBlogPostListItemReadModel]: ...
