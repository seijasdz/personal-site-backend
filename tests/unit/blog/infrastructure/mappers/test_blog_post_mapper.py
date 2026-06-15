from datetime import UTC, datetime
from uuid import uuid4

from tests.unit.blog.conftest import BlogPostFactory

from core.uuid7 import uuid7
from modules.blog.domain.value_objects.blog_post_related_post_link import (
    BlogPostRelatedPostLink,
)
from modules.blog.domain.value_objects.blog_post_technology_link import (
    BlogPostTechnologyLink,
)
from modules.blog.infrastructure.database.blog_join_models import (
    BlogPostRelatedPostModel,
    BlogPostTechnologyModel,
)
from modules.blog.infrastructure.mappers.blog_post_mapper import BlogPostMapper


def test_mapper_round_trip() -> None:
    post = BlogPostFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    model = BlogPostMapper.to_model(post)
    loaded = BlogPostMapper.to_domain(
        model,
        tag_models=[],
        technology_models=[],
        related_post_models=[],
    )

    assert loaded.id == post.id
    assert loaded.slug == post.slug
    assert loaded.publication_status == post.publication_status


def test_mapper_persists_technology_and_related_links() -> None:
    technology_id = uuid4()
    related_id = uuid4()
    post = BlogPostFactory.create(
        id=uuid7(),
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
        technologies=[
            BlogPostTechnologyLink(technology_id=technology_id, display_order=0)
        ],
        related_posts=[
            BlogPostRelatedPostLink(related_post_id=related_id, display_order=0)
        ],
    )

    technology_models = BlogPostMapper.to_technology_models(post)
    related_models = BlogPostMapper.to_related_post_models(post)

    assert isinstance(technology_models[0], BlogPostTechnologyModel)
    assert isinstance(related_models[0], BlogPostRelatedPostModel)


def test_mapper_applies_search_vector() -> None:
    post = BlogPostFactory.create(
        id=uuid7(),
        title="Search Title",
        excerpt="Search Excerpt",
        content="Search Content",
        created_at=datetime(2026, 1, 1, tzinfo=UTC),
    )
    model = BlogPostMapper.to_model(post)

    assert model.search_vector is not None
