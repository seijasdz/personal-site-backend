import pytest

from modules.auth.domain.exceptions.identity_errors import InvalidDisplayNameError
from modules.auth.domain.value_objects.display_name import DisplayName


def test_display_name_strips_surrounding_whitespace() -> None:
    display_name = DisplayName("  Admin User  ")

    assert display_name.value == "Admin User"


def test_equal_display_names_are_equal() -> None:
    first = DisplayName("Admin User")
    second = DisplayName("Admin User")

    assert first == second


def test_display_name_rejects_empty_value() -> None:
    with pytest.raises(InvalidDisplayNameError, match="must not be empty"):
        DisplayName("   ")


def test_display_name_rejects_value_exceeding_max_length() -> None:
    with pytest.raises(InvalidDisplayNameError, match="must not exceed 120"):
        DisplayName("a" * 121)
