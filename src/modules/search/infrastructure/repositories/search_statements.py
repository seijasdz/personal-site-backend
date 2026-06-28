from sqlalchemy import Select, func, literal, select

from modules.blog.infrastructure.database.blog_post_model import BlogPostModel
from modules.projects.infrastructure.database.project_model import ProjectModel
from modules.search.domain.enums.search_content_type import SearchContentType
from modules.search.domain.value_objects.search_criteria import SearchCriteria
from modules.search.infrastructure.repositories.search_query_support import (
    build_tsquery,
)
from shared.domain.enums.publication_status import PublicationStatus


def build_project_search_statement(criteria: SearchCriteria) -> Select:
    tsquery = build_tsquery(criteria.normalized_query)
    rank = func.ts_rank(ProjectModel.search_vector, tsquery).label("rank")
    statement = (
        select(
            ProjectModel.id.label("id"),
            literal(SearchContentType.PROJECT.value).label("content_type"),
            ProjectModel.title.label("title"),
            ProjectModel.slug.label("slug"),
            ProjectModel.summary.label("excerpt_or_summary"),
            rank,
            ProjectModel.is_featured.label("is_featured"),
            func.coalesce(
                ProjectModel.publish_at,
                ProjectModel.updated_at,
            ).label("published_at"),
            ProjectModel.cover_media_id.label("cover_media_id"),
        )
        .where(
            ProjectModel.publication_status == PublicationStatus.PUBLISHED,
            ProjectModel.deleted_at.is_(None),
            ProjectModel.search_vector.op("@@")(tsquery),
        )
    )
    if criteria.featured_only:
        statement = statement.where(ProjectModel.is_featured.is_(True))
    return statement


def build_blog_search_statement(criteria: SearchCriteria) -> Select:
    tsquery = build_tsquery(criteria.normalized_query)
    rank = func.ts_rank(BlogPostModel.search_vector, tsquery).label("rank")
    statement = (
        select(
            BlogPostModel.id.label("id"),
            literal(SearchContentType.BLOG.value).label("content_type"),
            BlogPostModel.title.label("title"),
            BlogPostModel.slug.label("slug"),
            BlogPostModel.excerpt.label("excerpt_or_summary"),
            rank,
            BlogPostModel.is_featured.label("is_featured"),
            func.coalesce(
                BlogPostModel.publish_at,
                BlogPostModel.updated_at,
            ).label("published_at"),
            BlogPostModel.cover_media_id.label("cover_media_id"),
        )
        .where(
            BlogPostModel.publication_status == PublicationStatus.PUBLISHED,
            BlogPostModel.deleted_at.is_(None),
            BlogPostModel.search_vector.op("@@")(tsquery),
        )
    )
    if criteria.featured_only:
        statement = statement.where(BlogPostModel.is_featured.is_(True))
    return statement
