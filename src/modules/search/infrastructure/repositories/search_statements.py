from sqlalchemy import Select, func, literal, select

from modules.ai.infrastructure.database.ai_showcase_models import AiShowcaseEntryModel
from modules.architecture.infrastructure.database.architecture_models import (
    ArchitectureEntryModel,
)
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


def build_architecture_search_statement(criteria: SearchCriteria) -> Select:
    tsquery = build_tsquery(criteria.normalized_query)
    rank = func.ts_rank(ArchitectureEntryModel.search_vector, tsquery).label("rank")
    statement = (
        select(
            ArchitectureEntryModel.id.label("id"),
            literal(SearchContentType.ARCHITECTURE.value).label("content_type"),
            ArchitectureEntryModel.title.label("title"),
            ArchitectureEntryModel.slug.label("slug"),
            ArchitectureEntryModel.summary.label("excerpt_or_summary"),
            rank,
            ArchitectureEntryModel.is_featured.label("is_featured"),
            ArchitectureEntryModel.updated_at.label("published_at"),
            ArchitectureEntryModel.cover_media_id.label("cover_media_id"),
        )
        .where(
            ArchitectureEntryModel.publication_status == PublicationStatus.PUBLISHED,
            ArchitectureEntryModel.deleted_at.is_(None),
            ArchitectureEntryModel.search_vector.op("@@")(tsquery),
        )
    )
    if criteria.featured_only:
        statement = statement.where(ArchitectureEntryModel.is_featured.is_(True))
    return statement


def build_ai_showcase_search_statement(criteria: SearchCriteria) -> Select:
    tsquery = build_tsquery(criteria.normalized_query)
    rank = func.ts_rank(AiShowcaseEntryModel.search_vector, tsquery).label("rank")
    statement = (
        select(
            AiShowcaseEntryModel.id.label("id"),
            literal(SearchContentType.AI_SHOWCASE.value).label("content_type"),
            AiShowcaseEntryModel.title.label("title"),
            AiShowcaseEntryModel.slug.label("slug"),
            AiShowcaseEntryModel.summary.label("excerpt_or_summary"),
            rank,
            AiShowcaseEntryModel.is_featured.label("is_featured"),
            AiShowcaseEntryModel.updated_at.label("published_at"),
            AiShowcaseEntryModel.cover_media_id.label("cover_media_id"),
        )
        .where(
            AiShowcaseEntryModel.publication_status == PublicationStatus.PUBLISHED,
            AiShowcaseEntryModel.deleted_at.is_(None),
            AiShowcaseEntryModel.search_vector.op("@@")(tsquery),
        )
    )
    if criteria.featured_only:
        statement = statement.where(AiShowcaseEntryModel.is_featured.is_(True))
    return statement
