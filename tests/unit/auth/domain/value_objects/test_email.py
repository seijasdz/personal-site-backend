import pytest

from modules.auth.domain.exceptions.identity_errors import InvalidEmailError
from modules.auth.domain.value_objects.email import Email


def test_email_normalizes_to_lowercase() -> None:
    email = Email("Admin@Example.COM")

    assert email.value == "admin@example.com"


def test_equal_emails_are_equal() -> None:
    first = Email("admin@example.com")
    second = Email("ADMIN@example.com")

    assert first == second


def test_email_rejects_empty_value() -> None:
    with pytest.raises(InvalidEmailError, match="must not be empty"):
        Email("")


def test_email_rejects_invalid_format() -> None:
    with pytest.raises(InvalidEmailError, match="Invalid email address"):
        Email("not-an-email")


def test_email_rejects_value_exceeding_max_length() -> None:
    local_part = "a" * 310
    with pytest.raises(InvalidEmailError, match="must not exceed 320"):
        Email(f"{local_part}@example.com")
