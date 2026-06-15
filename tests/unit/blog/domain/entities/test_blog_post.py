from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from tests.unit.blog.conftest import BlogPostFactory

from core.uuid7 import uuid7
from modules.blog.domain.entities.blog_post import BlogPost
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


def test_blog_post_create_defaults_to_draft() -> None:
    category_id = uuid4()
    post = BlogPost.create(
        id=uuid7(),
        title="Building APIs",
        slug="building-apis",
        excerpt="Excerpt",
        content="Content",
        reading_time=3,
        category_id=category_id,
        created_by=uuid4(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )

    assert post.publication_status == PublicationStatus.DRAFT
    assert post.is_featured is False
    assert post.category_id == category_id


def test_blog_post_publish_transitions_to_published() -> None:
    post = BlogPostFactory.create_draft()
    actor_id = uuid4()
    updated_at = datetime(2026, 1, 2, tzinfo=UTC)

    post.publish(updated_by=actor_id, updated_at=updated_at)

    assert post.publication_status == PublicationStatus.PUBLISHED
    assert post.updated_by == actor_id


def test_blog_post_publish_rejects_already_published() -> None:
    post = BlogPostFactory.create_published()

    with pytest.raises(InvalidBlogPostError, match="already published"):
        post.publish(updated_by=uuid4(), updated_at=datetime(2026, 1, 2, tzinfo=UTC))


def test_blog_post_archive_requires_published_state() -> None:
    post = BlogPostFactory.create_draft()

    with pytest.raises(InvalidBlogPostError, match="published"):
        post.archive(updated_by=uuid4(), updated_at=datetime(2026, 1, 2, tzinfo=UTC))


def test_blog_post_archive_transitions_to_archived() -> None:
    post = BlogPostFactory.create_published()
    actor_id = uuid4()
    updated_at = datetime(2026, 1, 2, tzinfo=UTC)

    post.archive(updated_by=actor_id, updated_at=updated_at)

    assert post.publication_status == PublicationStatus.ARCHIVED


def test_archived_blog_post_can_be_published_again() -> None:
    post = BlogPostFactory.create_published(publication_status=PublicationStatus.ARCHIVED)
    actor_id = uuid4()
    updated_at = datetime(2026, 1, 3, tzinfo=UTC)

    post.publish(updated_by=actor_id, updated_at=updated_at)

    assert post.publication_status == PublicationStatus.PUBLISHED
    assert post.updated_by == actor_id


def test_blog_post_update_rejects_featured_when_not_published() -> None:
    post = BlogPostFactory.create_draft()

    with pytest.raises(InvalidBlogPostError, match="Featured"):
        post.update(
            title=post.title,
            slug=post.slug,
            excerpt=post.excerpt,
            content=post.content,
            reading_time=post.reading_time,
            category_id=post.category_id,
            is_featured=True,
            updated_by=uuid4(),
            updated_at=datetime(2026, 1, 2, tzinfo=UTC),
            seo_meta=post.seo_meta,
        )


def test_blog_post_allows_featured_when_published() -> None:
    post = BlogPostFactory.create_published()

    post.update(
        title=post.title,
        slug=post.slug,
        excerpt=post.excerpt,
        content=post.content,
        reading_time=post.reading_time,
        category_id=post.category_id,
        is_featured=True,
        updated_by=uuid4(),
        updated_at=datetime(2026, 1, 2, tzinfo=UTC),
        seo_meta=post.seo_meta,
    )

    assert post.is_featured is True


def test_blog_post_rejects_duplicate_tags() -> None:
    tag_id = uuid4()
    with pytest.raises(DuplicateBlogPostTagError):
        BlogPostFactory.create(
            tags=[
                BlogPostTagLink(tag_id=tag_id),
                BlogPostTagLink(tag_id=tag_id),
            ]
        )


def test_blog_post_rejects_duplicate_technologies() -> None:
    technology_id = uuid4()
    with pytest.raises(DuplicateBlogPostTechnologyError):
        BlogPostFactory.create(
            technologies=[
                BlogPostTechnologyLink(technology_id=technology_id, display_order=0),
                BlogPostTechnologyLink(technology_id=technology_id, display_order=1),
            ]
        )


def test_blog_post_rejects_self_related_reference() -> None:
    post_id = uuid7()
    with pytest.raises(SelfRelatedBlogPostError):
        BlogPostFactory.create(
            id=post_id,
            related_posts=[
                BlogPostRelatedPostLink(
                    related_post_id=post_id,
                    display_order=0,
                )
            ],
        )


def test_blog_post_rejects_duplicate_related_posts() -> None:
    related_id = uuid4()
    with pytest.raises(DuplicateRelatedBlogPostError):
        BlogPostFactory.create(
            related_posts=[
                BlogPostRelatedPostLink(
                    related_post_id=related_id,
                    display_order=0,
                ),
                BlogPostRelatedPostLink(
                    related_post_id=related_id,
                    display_order=1,
                ),
            ],
        )


def test_blog_post_rejects_publish_at_in_past() -> None:
    now = datetime(2026, 1, 1, tzinfo=UTC)
    with pytest.raises(InvalidBlogPostError, match="publish_at"):
        BlogPost.create(
            id=uuid7(),
            title="Building APIs",
            slug="building-apis",
            excerpt="Excerpt",
            content="Content",
            reading_time=3,
            category_id=uuid4(),
            created_by=uuid4(),
            created_at=now,
            publish_at=now,
        )


def test_blog_post_accepts_future_publish_at() -> None:
    now = datetime(2026, 1, 1, tzinfo=UTC)
    post = BlogPost.create(
        id=uuid7(),
        title="Building APIs",
        slug="building-apis",
        excerpt="Excerpt",
        content="Content",
        reading_time=3,
        category_id=uuid4(),
        created_by=uuid4(),
        created_at=now,
        publish_at=now + timedelta(days=1),
    )

    assert post.publish_at is not None


def test_blog_post_soft_delete_marks_deleted_at() -> None:
    post = BlogPostFactory.create_draft()
    deleted_at = datetime(2026, 1, 3, tzinfo=UTC)
    actor_id = uuid4()

    post.soft_delete(at=deleted_at, deleted_by=actor_id)

    assert post.deleted_at == deleted_at


def test_deleted_blog_post_cannot_be_updated() -> None:
    post = BlogPostFactory.create(deleted_at=datetime(2026, 1, 3, tzinfo=UTC))

    with pytest.raises(BlogPostAlreadyDeletedError):
        post.update(
            title=post.title,
            slug=post.slug,
            excerpt=post.excerpt,
            content=post.content,
            reading_time=post.reading_time,
            category_id=post.category_id,
            is_featured=False,
            updated_by=uuid4(),
            updated_at=datetime(2026, 1, 4, tzinfo=UTC),
            seo_meta=post.seo_meta,
        )


def test_blog_post_rejects_featured_at_construction_when_not_published() -> None:
    with pytest.raises(InvalidBlogPostError, match="Featured"):
        BlogPostFactory.create(
            publication_status=PublicationStatus.DRAFT,
            is_featured=True,
        )
