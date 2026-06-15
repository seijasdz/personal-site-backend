import pytest

from shared.domain.exceptions.slug_errors import InvalidSlugError
from shared.domain.services.default_slug_service import DefaultSlugService
from shared.value_objects.slug import Slug


@pytest.fixture
def slug_service() -> DefaultSlugService:
    return DefaultSlugService()


def test_generate_from_text_normalizes_spaces(slug_service: DefaultSlugService) -> None:
    slug = slug_service.generate_from_text("Hello World")

    assert slug == Slug("hello-world")


def test_generate_from_text_normalizes_unicode(
    slug_service: DefaultSlugService,
) -> None:
    slug = slug_service.generate_from_text("José Hernández")

    assert slug == Slug("jose-hernandez")


def test_generate_from_text_strips_special_characters(
    slug_service: DefaultSlugService,
) -> None:
    slug = slug_service.generate_from_text("C++ API")

    assert slug == Slug("c-api")


def test_normalize_delegates_to_generate_from_text(
    slug_service: DefaultSlugService,
) -> None:
    slug = slug_service.normalize("Hello World")

    assert slug == Slug("hello-world")


def test_generate_from_text_collapses_consecutive_separators(
    slug_service: DefaultSlugService,
) -> None:
    slug = slug_service.generate_from_text("hello---world")

    assert slug == Slug("hello-world")


def test_generate_from_text_strips_leading_and_trailing_separators(
    slug_service: DefaultSlugService,
) -> None:
    slug = slug_service.generate_from_text("---hello world---")

    assert slug == Slug("hello-world")


def test_generate_from_text_rejects_empty_source_text(
    slug_service: DefaultSlugService,
) -> None:
    with pytest.raises(InvalidSlugError, match="cannot produce a valid slug"):
        slug_service.generate_from_text("")


def test_generate_from_text_rejects_whitespace_only_source_text(
    slug_service: DefaultSlugService,
) -> None:
    with pytest.raises(InvalidSlugError, match="cannot produce a valid slug"):
        slug_service.generate_from_text("   ")


def test_generate_from_text_rejects_special_characters_only(
    slug_service: DefaultSlugService,
) -> None:
    with pytest.raises(InvalidSlugError, match="cannot produce a valid slug"):
        slug_service.generate_from_text("+++")
