from shared.presentation.uuid_form import normalize_optional_uuid


def test_normalize_optional_uuid_accepts_none() -> None:
    assert normalize_optional_uuid(None) is None


def test_normalize_optional_uuid_accepts_empty_string() -> None:
    assert normalize_optional_uuid("") is None


def test_normalize_optional_uuid_preserves_other_values() -> None:
    value = "01932f5a-7b3a-7000-8000-000000000001"
    assert normalize_optional_uuid(value) == value
