from datetime import UTC, datetime
from uuid import UUID, uuid4

from core.uuid7 import uuid7
from modules.blog.domain.entities.blog_category import BlogCategory
from modules.blog.domain.entities.blog_post import BlogPost
from modules.blog.domain.entities.blog_tag import BlogTag
from modules.blog.domain.value_objects.blog_post_related_post_link import (
    BlogPostRelatedPostLink,
)
from modules.blog.domain.value_objects.blog_post_tag_link import BlogPostTagLink
from modules.blog.domain.value_objects.blog_post_technology_link import (
    BlogPostTechnologyLink,
)
from shared.domain.enums.publication_status import PublicationStatus
from shared.value_objects.seo_meta import SeoMeta


class BlogCategoryFactory:
    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        name: str = "Engineering",
        slug: str = "engineering",
        description: str | None = "Engineering posts.",
        created_by: UUID | None = None,
        updated_by: UUID | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> BlogCategory:
        actor_id = created_by or uuid4()
        now = created_at or datetime(2026, 1, 1, tzinfo=UTC)
        return BlogCategory(
            id=id or uuid7(),
            name=name,
            slug=slug,
            description=description,
            created_by=actor_id,
            updated_by=updated_by or actor_id,
            created_at=now,
            updated_at=updated_at or now,
        )


class BlogTagFactory:
    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        name: str = "Python",
        slug: str = "python",
        created_by: UUID | None = None,
        updated_by: UUID | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> BlogTag:
        actor_id = created_by or uuid4()
        now = created_at or datetime(2026, 1, 1, tzinfo=UTC)
        return BlogTag(
            id=id or uuid7(),
            name=name,
            slug=slug,
            created_by=actor_id,
            updated_by=updated_by or actor_id,
            created_at=now,
            updated_at=updated_at or now,
        )


class BlogPostFactory:
    @staticmethod
    def create(
        *,
        id: UUID | None = None,
        title: str = "Building APIs",
        slug: str = "building-apis",
        excerpt: str = "A short excerpt.",
        content: str = "Detailed blog post content.",
        reading_time: int = 5,
        publication_status: PublicationStatus = PublicationStatus.DRAFT,
        is_featured: bool = False,
        publish_at: datetime | None = None,
        seo_meta: SeoMeta | None = None,
        cover_media_id: UUID | None = None,
        category_id: UUID | None = None,
        tags: list[BlogPostTagLink] | None = None,
        technologies: list[BlogPostTechnologyLink] | None = None,
        related_posts: list[BlogPostRelatedPostLink] | None = None,
        created_by: UUID | None = None,
        updated_by: UUID | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
        deleted_at: datetime | None = None,
    ) -> BlogPost:
        actor_id = created_by or uuid4()
        now = created_at or datetime(2026, 1, 1, tzinfo=UTC)
        return BlogPost(
            id=id or uuid7(),
            title=title,
            slug=slug,
            excerpt=excerpt,
            content=content,
            reading_time=reading_time,
            publication_status=publication_status,
            is_featured=is_featured,
            publish_at=publish_at,
            seo_meta=seo_meta or SeoMeta(),
            cover_media_id=cover_media_id,
            category_id=category_id or uuid4(),
            tags=tags or [],
            technologies=technologies or [],
            related_posts=related_posts or [],
            created_by=actor_id,
            updated_by=updated_by or actor_id,
            created_at=now,
            updated_at=updated_at or now,
            deleted_at=deleted_at,
        )

    @staticmethod
    def create_draft(**kwargs: object) -> BlogPost:
        return BlogPostFactory.create(**kwargs)  # type: ignore[arg-type]

    @staticmethod
    def create_published(
        *,
        publication_status: PublicationStatus = PublicationStatus.PUBLISHED,
        is_featured: bool = False,
        **kwargs: object,
    ) -> BlogPost:
        return BlogPostFactory.create(
            publication_status=publication_status,
            is_featured=is_featured,
            **kwargs,  # type: ignore[arg-type]
        )
