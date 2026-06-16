import pytest

from core.database.pagination import PageRequest
from modules.search.application.exceptions.search_application_errors import (
    InvalidSearchQueryError,
)
from modules.search.application.mappers.search_application_mapper import (
    SearchApplicationMapper,
)
from modules.search.application.queries.search_queries import SearchContentQuery
from modules.search.domain.enums.search_content_type import SearchContentType


def test_page_request_rejects_page_zero() -> None:
    with pytest.raises(InvalidSearchQueryError, match="page"):
        SearchApplicationMapper.to_criteria_from_content_query(
            SearchContentQuery(query="test", page=0)
        )


def test_page_request_rejects_page_size_over_limit() -> None:
    with pytest.raises(InvalidSearchQueryError, match="page_size"):
        SearchApplicationMapper.to_criteria_from_content_query(
            SearchContentQuery(query="test", page_size=101)
        )


def test_page_request_accepts_valid_boundaries() -> None:
    criteria = SearchApplicationMapper.to_criteria_from_content_query(
        SearchContentQuery(query="test", page=1, page_size=100)
    )

    assert criteria.page_request.page == 1
    assert criteria.page_request.page_size == 100


def test_search_criteria_includes_all_content_types_by_default() -> None:
    criteria = SearchApplicationMapper.to_criteria_from_content_query(
        SearchContentQuery(query="test")
    )

    assert criteria.content_types is None
    assert criteria.includes_content_type(SearchContentType.PROJECT) is True
    assert criteria.includes_content_type(SearchContentType.AI_SHOWCASE) is True
