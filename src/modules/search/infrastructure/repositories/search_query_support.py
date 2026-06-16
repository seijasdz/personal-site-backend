from sqlalchemy import Select, func, select
from sqlalchemy.sql.selectable import CompoundSelect

from core.database.pagination import PaginatedResult
from modules.search.domain.read_models.search_result import SearchResult
from modules.search.domain.value_objects.search_criteria import SearchCriteria


def empty_search_page(criteria: SearchCriteria) -> PaginatedResult[SearchResult]:
    return PaginatedResult(
        items=[],
        page=criteria.page_request.page,
        page_size=criteria.page_request.page_size,
        total=0,
    )


def build_tsquery(query: str):
    return func.plainto_tsquery("english", query)


def map_search_row(row) -> SearchResult:
    from modules.search.domain.enums.search_content_type import SearchContentType

    return SearchResult(
        id=row.id,
        content_type=SearchContentType(row.content_type),
        title=row.title,
        slug=row.slug,
        excerpt_or_summary=row.excerpt_or_summary,
        rank=float(row.rank),
        is_featured=row.is_featured,
        published_at=row.published_at,
        cover_media_id=row.cover_media_id,
    )


async def execute_paginated_search(
    *,
    session,
    criteria: SearchCriteria,
    union_statement: Select | CompoundSelect,
) -> PaginatedResult[SearchResult]:
    subquery = union_statement.subquery()
    count_statement = select(func.count()).select_from(subquery)
    total = int((await session.execute(count_statement)).scalar_one())

    items_statement = (
        select(subquery)
        .order_by(subquery.c.rank.desc(), subquery.c.title.asc())
        .offset(criteria.page_request.offset)
        .limit(criteria.page_request.limit)
    )
    rows = (await session.execute(items_statement)).all()
    items = [map_search_row(row) for row in rows]

    return PaginatedResult(
        items=items,
        page=criteria.page_request.page,
        page_size=criteria.page_request.page_size,
        total=total,
    )
