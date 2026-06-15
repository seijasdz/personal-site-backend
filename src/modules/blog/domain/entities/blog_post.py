from __future__ import annotations

from datetime import datetime
from uuid import UUID

from modules.blog.domain.exceptions.blog_errors import (
    BlogPostAlreadyDeletedError,
    DuplicateBlogPostTagError,
    DuplicateBlogPostTechnologyError,
    DuplicateRelatedBlogPostError,
    InvalidBlogPostError,
    SelfRelatedBlogPostError,
)
from modules.blog.domain.value_objects.blog_post_related_post_link import (
    BlogPostRelatedPostLink,
)
from modules.blog.domain.value_objects.blog_post_tag_link import BlogPostTagLink
from modules.blog.domain.value_objects.blog_post_technology_link import (
    BlogPostTechnologyLink,
)
from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


class BlogPost:
    def __init__(
        self,
        *,
        id: UUID,
        title: str,
        slug: str,
        excerpt: str,
        content: str,
        reading_time: int,
        publication_status: PublicationStatus,
        is_featured: bool,
        publish_at: datetime | None,
        seo_meta: SeoMeta,
        cover_media_id: UUID | None,
        category_id: UUID,
        tags: list[BlogPostTagLink],
        technologies: list[BlogPostTechnologyLink],
        related_posts: list[BlogPostRelatedPostLink],
        created_by: UUID,
        updated_by: UUID,
        created_at: datetime,
        updated_at: datetime,
        deleted_at: datetime | None,
    ) -> None:
        self._id = id
        self._title = _normalize_required_text(title, "title")
        self._slug = _normalize_required_text(slug, "slug")
        self._excerpt = _normalize_required_text(excerpt, "excerpt")
        self._content = _normalize_required_text(content, "content")
        self._reading_time = _normalize_reading_time(reading_time)
        self._publication_status = publication_status
        self._is_featured = is_featured
        self._publish_at = publish_at
        self._seo_meta = seo_meta
        self._cover_media_id = cover_media_id
        self._category_id = category_id
        self._tags = _normalize_tags(tags)
        self._technologies = _normalize_technologies(technologies)
        self._related_posts = _normalize_related_posts(id, related_posts)
        self._created_by = created_by
        self._updated_by = updated_by
        self._created_at = created_at
        self._updated_at = updated_at
        self._deleted_at = deleted_at
        _validate_featured_state(is_featured, publication_status)

    @classmethod
    def create(
        cls,
        *,
        id: UUID,
        title: str,
        slug: str,
        excerpt: str,
        content: str,
        reading_time: int,
        category_id: UUID,
        created_by: UUID,
        created_at: datetime,
        seo_meta: SeoMeta | None = None,
        publish_at: datetime | None = None,
        cover_media_id: UUID | None = None,
        tags: list[BlogPostTagLink] | None = None,
        technologies: list[BlogPostTechnologyLink] | None = None,
        related_posts: list[BlogPostRelatedPostLink] | None = None,
    ) -> BlogPost:
        if publish_at is not None:
            _validate_publish_at(publish_at, reference_time=created_at)

        return cls(
            id=id,
            title=title,
            slug=slug,
            excerpt=excerpt,
            content=content,
            reading_time=reading_time,
            publication_status=PublicationStatus.DRAFT,
            is_featured=False,
            publish_at=publish_at,
            seo_meta=seo_meta or SeoMeta(),
            cover_media_id=cover_media_id,
            category_id=category_id,
            tags=tags or [],
            technologies=technologies or [],
            related_posts=related_posts or [],
            created_by=created_by,
            updated_by=created_by,
            created_at=created_at,
            updated_at=created_at,
            deleted_at=None,
        )

    @property
    def id(self) -> UUID:
        return self._id

    @property
    def title(self) -> str:
        return self._title

    @property
    def slug(self) -> str:
        return self._slug

    @property
    def excerpt(self) -> str:
        return self._excerpt

    @property
    def content(self) -> str:
        return self._content

    @property
    def reading_time(self) -> int:
        return self._reading_time

    @property
    def publication_status(self) -> PublicationStatus:
        return self._publication_status

    @property
    def is_featured(self) -> bool:
        return self._is_featured

    @property
    def publish_at(self) -> datetime | None:
        return self._publish_at

    @property
    def seo_meta(self) -> SeoMeta:
        return self._seo_meta

    @property
    def cover_media_id(self) -> UUID | None:
        return self._cover_media_id

    @property
    def category_id(self) -> UUID:
        return self._category_id

    @property
    def tags(self) -> list[BlogPostTagLink]:
        return list(self._tags)

    @property
    def technologies(self) -> list[BlogPostTechnologyLink]:
        return list(self._technologies)

    @property
    def related_posts(self) -> list[BlogPostRelatedPostLink]:
        return list(self._related_posts)

    @property
    def created_by(self) -> UUID:
        return self._created_by

    @property
    def updated_by(self) -> UUID:
        return self._updated_by

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    @property
    def deleted_at(self) -> datetime | None:
        return self._deleted_at

    @property
    def is_deleted(self) -> bool:
        return self._deleted_at is not None

    def update(
        self,
        *,
        title: str,
        slug: str,
        excerpt: str,
        content: str,
        reading_time: int,
        category_id: UUID,
        is_featured: bool,
        updated_by: UUID,
        updated_at: datetime,
        seo_meta: SeoMeta,
        publish_at: datetime | None = None,
        cover_media_id: UUID | None = None,
        tags: list[BlogPostTagLink] | None = None,
        technologies: list[BlogPostTechnologyLink] | None = None,
        related_posts: list[BlogPostRelatedPostLink] | None = None,
    ) -> None:
        if self._deleted_at is not None:
            raise BlogPostAlreadyDeletedError("Deleted blog posts cannot be updated.")

        if publish_at is not None:
            _validate_publish_at(publish_at, reference_time=updated_at)

        next_status = self._publication_status
        if next_status == PublicationStatus.PUBLISHED:
            _validate_publishable_content(title=title, slug=slug, content=content)

        _validate_featured_state(is_featured, next_status)

        self._title = _normalize_required_text(title, "title")
        self._slug = _normalize_required_text(slug, "slug")
        self._excerpt = _normalize_required_text(excerpt, "excerpt")
        self._content = _normalize_required_text(content, "content")
        self._reading_time = _normalize_reading_time(reading_time)
        self._category_id = category_id
        self._is_featured = is_featured
        self._publish_at = publish_at
        self._seo_meta = seo_meta
        self._cover_media_id = cover_media_id
        self._tags = _normalize_tags(tags or [])
        self._technologies = _normalize_technologies(technologies or [])
        self._related_posts = _normalize_related_posts(self._id, related_posts or [])
        self._updated_by = updated_by
        self._updated_at = updated_at

    def publish(self, *, updated_by: UUID, updated_at: datetime) -> None:
        if self._deleted_at is not None:
            raise BlogPostAlreadyDeletedError("Deleted blog posts cannot be published.")

        if self._publication_status == PublicationStatus.PUBLISHED:
            raise InvalidBlogPostError("Blog post is already published.")

        _validate_publishable_content(
            title=self._title,
            slug=self._slug,
            content=self._content,
        )

        self._publication_status = PublicationStatus.PUBLISHED
        self._updated_by = updated_by
        self._updated_at = updated_at

    def archive(self, *, updated_by: UUID, updated_at: datetime) -> None:
        if self._deleted_at is not None:
            raise BlogPostAlreadyDeletedError("Deleted blog posts cannot be archived.")

        if self._publication_status != PublicationStatus.PUBLISHED:
            raise InvalidBlogPostError("Only published blog posts can be archived.")

        self._publication_status = PublicationStatus.ARCHIVED
        self._updated_by = updated_by
        self._updated_at = updated_at

    def soft_delete(self, *, at: datetime, deleted_by: UUID) -> None:
        if self._deleted_at is not None:
            raise BlogPostAlreadyDeletedError("Blog post is already deleted.")
        self._deleted_at = at
        self._updated_by = deleted_by
        self._updated_at = at


def _normalize_required_text(value: str, field_name: str) -> str:
    normalized = value.strip()
    if not normalized:
        raise InvalidBlogPostError(f"{field_name} must not be empty.")
    return normalized


def _normalize_reading_time(value: int) -> int:
    if value < 0:
        raise InvalidBlogPostError("reading_time must be greater than or equal to 0.")
    return value


def _normalize_tags(tags: list[BlogPostTagLink]) -> list[BlogPostTagLink]:
    seen: set[UUID] = set()
    for link in tags:
        if link.tag_id in seen:
            raise DuplicateBlogPostTagError(
                "Duplicate tag assignments are not allowed."
            )
        seen.add(link.tag_id)
    return list(tags)


def _normalize_technologies(
    technologies: list[BlogPostTechnologyLink],
) -> list[BlogPostTechnologyLink]:
    seen: set[UUID] = set()
    for link in technologies:
        if link.technology_id in seen:
            raise DuplicateBlogPostTechnologyError(
                "Duplicate technology assignments are not allowed."
            )
        seen.add(link.technology_id)
    return list(technologies)


def _normalize_related_posts(
    blog_post_id: UUID,
    related_posts: list[BlogPostRelatedPostLink],
) -> list[BlogPostRelatedPostLink]:
    seen: set[UUID] = set()
    for link in related_posts:
        if link.related_post_id == blog_post_id:
            raise SelfRelatedBlogPostError(
                "A blog post cannot reference itself as related."
            )
        if link.related_post_id in seen:
            raise DuplicateRelatedBlogPostError(
                "Duplicate related blog post assignments are not allowed."
            )
        seen.add(link.related_post_id)
    return list(related_posts)


def _validate_publishable_content(*, title: str, slug: str, content: str) -> None:
    for field_name, value in (
        ("title", title),
        ("slug", slug),
        ("content", content),
    ):
        if not value.strip():
            raise InvalidBlogPostError(
                f"Published blog posts must have a non-empty {field_name}."
            )


def _validate_featured_state(
    is_featured: bool,
    publication_status: PublicationStatus,
) -> None:
    if is_featured and publication_status != PublicationStatus.PUBLISHED:
        raise InvalidBlogPostError("Featured blog posts must already be published.")


def _validate_publish_at(publish_at: datetime, *, reference_time: datetime) -> None:
    if publish_at <= reference_time:
        raise InvalidBlogPostError("publish_at must be in the future.")
