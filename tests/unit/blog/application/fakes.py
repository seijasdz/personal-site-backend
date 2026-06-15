from __future__ import annotations

from collections.abc import Callable
from types import TracebackType
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from core.database.pagination import PageRequest, PaginatedResult
from core.database.unit_of_work import UnitOfWork
from core.events.domain_event import DomainEvent
from core.events.event_dispatcher import EventDispatcher
from modules.blog.domain.entities.blog_category import BlogCategory
from modules.blog.domain.entities.blog_post import BlogPost
from modules.blog.domain.entities.blog_tag import BlogTag
from modules.blog.domain.exceptions.blog_errors import DuplicateBlogPostSlugError
from modules.blog.domain.repositories.blog_category_repository import (
    BlogCategoryRepository,
)
from modules.blog.domain.repositories.blog_post_repository import BlogPostRepository
from modules.blog.domain.repositories.blog_tag_repository import BlogTagRepository
from modules.media.application.contracts.media_asset_existence_port import (
    MediaAssetExistencePort,
)
from modules.technologies.application.contracts.technology_existence_port import (
    TechnologyExistencePort,
)


class FakeBlogCategoryRepository(BlogCategoryRepository):
    def __init__(
        self,
        *,
        categories: dict[UUID, BlogCategory] | None = None,
    ) -> None:
        self.saved: dict[UUID, BlogCategory] = dict(categories or {})

    async def get_by_id(self, category_id: UUID) -> BlogCategory | None:
        return self.saved.get(category_id)

    async def get_by_slug(self, slug: str) -> BlogCategory | None:
        for category in self.saved.values():
            if category.slug == slug:
                return category
        return None

    async def list_categories(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[BlogCategory]:
        items = sorted(
            self.saved.values(),
            key=lambda item: (item.created_at, item.name),
            reverse=True,
        )
        start = page_request.offset
        end = start + page_request.limit
        page_items = items[start:end]
        return PaginatedResult(
            items=page_items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=len(items),
        )

    async def save(self, category: BlogCategory) -> None:
        self.saved[category.id] = category

    async def delete(self, category_id: UUID) -> None:
        self.saved.pop(category_id, None)


class FakeBlogTagRepository(BlogTagRepository):
    def __init__(
        self,
        *,
        tags: dict[UUID, BlogTag] | None = None,
    ) -> None:
        self.saved: dict[UUID, BlogTag] = dict(tags or {})

    async def get_by_id(self, tag_id: UUID) -> BlogTag | None:
        return self.saved.get(tag_id)

    async def get_by_slug(self, slug: str) -> BlogTag | None:
        for tag in self.saved.values():
            if tag.slug == slug:
                return tag
        return None

    async def list_tags(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[BlogTag]:
        items = sorted(
            self.saved.values(),
            key=lambda item: (item.created_at, item.name),
            reverse=True,
        )
        start = page_request.offset
        end = start + page_request.limit
        page_items = items[start:end]
        return PaginatedResult(
            items=page_items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=len(items),
        )

    async def save(self, tag: BlogTag) -> None:
        self.saved[tag.id] = tag

    async def delete(self, tag_id: UUID) -> None:
        self.saved.pop(tag_id, None)


class FakeBlogPostRepository(BlogPostRepository):
    def __init__(
        self,
        *,
        posts: dict[UUID, BlogPost] | None = None,
        fail_save: bool = False,
    ) -> None:
        self.fail_save = fail_save
        self.saved: dict[UUID, BlogPost] = dict(posts or {})

    async def get_by_id(self, blog_post_id: UUID) -> BlogPost | None:
        post = self.saved.get(blog_post_id)
        if post is None or post.is_deleted:
            return None
        return post

    async def get_by_slug(self, slug: str) -> BlogPost | None:
        for post in self.saved.values():
            if post.slug == slug and not post.is_deleted:
                return post
        return None

    async def exists(self, blog_post_id: UUID) -> bool:
        post = self.saved.get(blog_post_id)
        return post is not None and not post.is_deleted

    async def list_blog_posts(
        self,
        page_request: PageRequest,
    ) -> PaginatedResult[BlogPost]:
        items = sorted(
            [post for post in self.saved.values() if not post.is_deleted],
            key=lambda item: (item.created_at, item.title),
            reverse=True,
        )
        start = page_request.offset
        end = start + page_request.limit
        page_items = items[start:end]
        return PaginatedResult(
            items=page_items,
            page=page_request.page,
            page_size=page_request.page_size,
            total=len(items),
        )

    async def save(self, blog_post: BlogPost) -> None:
        if self.fail_save:
            raise RuntimeError("Repository save failed.")
        for existing in self.saved.values():
            if existing.id != blog_post.id and existing.slug == blog_post.slug:
                raise DuplicateBlogPostSlugError("duplicate slug")
        self.saved[blog_post.id] = blog_post


class FakeUnitOfWork(UnitOfWork):
    def __init__(self, *, fail_commit: bool = False) -> None:
        self.fail_commit = fail_commit
        self.committed = False
        self._session = object()

    @property
    def session(self) -> AsyncSession:
        return self._session  # type: ignore[return-value]

    async def commit(self) -> None:
        if self.fail_commit:
            raise RuntimeError("Unit of work commit failed.")
        self.committed = True

    async def rollback(self) -> None:
        return None

    async def __aenter__(self) -> FakeUnitOfWork:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if exc_type is not None:
            await self.rollback()


class FakeMediaAssetExistencePort(MediaAssetExistencePort):
    def __init__(self, existing_ids: set[UUID] | None = None) -> None:
        self.existing_ids = existing_ids or set()

    async def exists(self, media_asset_id: UUID) -> bool:
        return media_asset_id in self.existing_ids


class FakeTechnologyExistencePort(TechnologyExistencePort):
    def __init__(self, existing_ids: set[UUID] | None = None) -> None:
        self.existing_ids = existing_ids or set()

    async def exists(self, technology_id: UUID) -> bool:
        return technology_id in self.existing_ids


class FakeEventDispatcher(EventDispatcher):
    def __init__(self) -> None:
        self.events: list[DomainEvent] = []

    def register(self, event_type, handler) -> None:
        _ = (event_type, handler)

    async def dispatch(self, event: DomainEvent) -> None:
        self.events.append(event)


def fake_category_repository_factory(
    repository: FakeBlogCategoryRepository,
) -> Callable[[object], BlogCategoryRepository]:
    def factory(_: object) -> BlogCategoryRepository:
        return repository

    return factory


def fake_tag_repository_factory(
    repository: FakeBlogTagRepository,
) -> Callable[[object], BlogTagRepository]:
    def factory(_: object) -> BlogTagRepository:
        return repository

    return factory


def fake_post_repository_factory(
    repository: FakeBlogPostRepository,
) -> Callable[[object], BlogPostRepository]:
    def factory(_: object) -> BlogPostRepository:
        return repository

    return factory


def fake_unit_of_work_factory(
    unit_of_work: FakeUnitOfWork,
) -> Callable[[], FakeUnitOfWork]:
    def factory() -> FakeUnitOfWork:
        return unit_of_work

    return factory
