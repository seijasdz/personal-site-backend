import pytest

from core.ai.mode import AIMode
from core.config.ai import normalize_ai_mode, normalize_optional_provider_name


def test_normalize_ai_mode_defaults_to_disabled() -> None:
    assert normalize_ai_mode(None) == AIMode.DISABLED
    assert normalize_ai_mode("") == AIMode.DISABLED
    assert normalize_ai_mode("   ") == AIMode.DISABLED


@pytest.mark.parametrize(
    ("raw_value", "expected"),
    [
        ("disabled", AIMode.DISABLED),
        ("mock", AIMode.MOCK),
        ("local", AIMode.LOCAL),
        ("cloud", AIMode.CLOUD),
        ("MOCK", AIMode.MOCK),
    ],
)
def test_normalize_ai_mode_accepts_valid_values(
    raw_value: str,
    expected: AIMode,
) -> None:
    assert normalize_ai_mode(raw_value) == expected


def test_normalize_ai_mode_rejects_invalid_value() -> None:
    with pytest.raises(ValueError, match="AI_MODE must be one of"):
        normalize_ai_mode("invalid")


def test_normalize_optional_provider_name() -> None:
    assert normalize_optional_provider_name(None, field_name="AI_PROVIDER") is None
    assert normalize_optional_provider_name("", field_name="AI_PROVIDER") is None
    assert normalize_optional_provider_name("  ", field_name="AI_PROVIDER") is None
    assert (
        normalize_optional_provider_name(" openai ", field_name="AI_PROVIDER")
        == "openai"
    )
