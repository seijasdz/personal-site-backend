import pytest

from shared.domain.exceptions.slug_errors import InvalidSlugError
from shared.value_objects.slug import Slug


def test_slug_accepts_valid_value() -> None:
    slug = Slug("hello-world")

    assert slug.value == "hello-world"


def test_slug_normalizes_case_and_whitespace() -> None:
    slug = Slug("  Hello-World  ")

    assert slug.value == "hello-world"


def test_slug_equality() -> None:
    assert Slug("hello-world") == Slug("HELLO-WORLD")


def test_slug_rejects_empty_value() -> None:
    with pytest.raises(InvalidSlugError, match="must not be empty"):
        Slug("")


def test_slug_rejects_whitespace_only_value() -> None:
    with pytest.raises(InvalidSlugError, match="must not be empty"):
        Slug("   ")


def test_slug_rejects_leading_hyphen() -> None:
    with pytest.raises(InvalidSlugError, match="Invalid slug"):
        Slug("-hello")


def test_slug_rejects_trailing_hyphen() -> None:
    with pytest.raises(InvalidSlugError, match="Invalid slug"):
        Slug("hello-")


def test_slug_rejects_consecutive_hyphens() -> None:
    with pytest.raises(InvalidSlugError, match="Invalid slug"):
        Slug("hello--world")


def test_slug_normalizes_uppercase_letters() -> None:
    slug = Slug("Hello")

    assert slug.value == "hello"


def test_slug_rejects_special_characters() -> None:
    with pytest.raises(InvalidSlugError, match="Invalid slug"):
        Slug("hello world")


def test_slug_rejects_value_exceeding_max_length() -> None:
    with pytest.raises(InvalidSlugError, match="must not exceed 255"):
        Slug("a" * 256)
