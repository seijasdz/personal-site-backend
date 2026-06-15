import pytest

from shared.presentation.json_form import (
    INVALID_JSON_MESSAGE,
    INVALID_JSON_OBJECT_MESSAGE,
    parse_optional_json_object,
)


def test_parse_optional_json_object_accepts_none() -> None:
    assert parse_optional_json_object(None) is None


def test_parse_optional_json_object_accepts_empty_string() -> None:
    assert parse_optional_json_object("") is None
    assert parse_optional_json_object("   ") is None


def test_parse_optional_json_object_accepts_dict() -> None:
    assert parse_optional_json_object({"source": "admin"}) == {"source": "admin"}


def test_parse_optional_json_object_parses_json_string() -> None:
    assert parse_optional_json_object('{"source": "admin"}') == {"source": "admin"}


def test_parse_optional_json_object_rejects_invalid_json() -> None:
    with pytest.raises(ValueError, match=INVALID_JSON_MESSAGE):
        parse_optional_json_object("not-json")


def test_parse_optional_json_object_rejects_json_array() -> None:
    with pytest.raises(ValueError, match=INVALID_JSON_OBJECT_MESSAGE):
        parse_optional_json_object('["value"]')


def test_parse_optional_json_object_rejects_json_scalar() -> None:
    with pytest.raises(ValueError, match=INVALID_JSON_OBJECT_MESSAGE):
        parse_optional_json_object('"value"')
