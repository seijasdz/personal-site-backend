import pytest

from core.database.pagination import PageRequest, PaginatedResult


def test_page_request_defaults() -> None:
    request = PageRequest()

    assert request.page == 1
    assert request.page_size == 20
    assert request.offset == 0
    assert request.limit == 20


def test_page_request_offset_and_limit() -> None:
    request = PageRequest(page=3, page_size=10)

    assert request.offset == 20
    assert request.limit == 10


@pytest.mark.parametrize(
    ("page", "page_size"),
    [
        (0, 20),
        (-1, 20),
        (1, 0),
        (1, 101),
    ],
)
def test_page_request_rejects_invalid_values(page: int, page_size: int) -> None:
    with pytest.raises(ValueError):
        PageRequest(page=page, page_size=page_size)


def test_paginated_result_pages() -> None:
    result = PaginatedResult(
        items=["a", "b"],
        page=1,
        page_size=20,
        total=150,
    )

    assert result.pages == 8


def test_paginated_result_pages_when_total_is_zero() -> None:
    result = PaginatedResult(items=[], page=1, page_size=20, total=0)

    assert result.pages == 0
