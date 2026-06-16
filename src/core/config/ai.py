from core.ai.mode import AIMode


def normalize_ai_mode(value: object) -> AIMode:
    if value is None or (isinstance(value, str) and not value.strip()):
        return AIMode.DISABLED

    if isinstance(value, AIMode):
        return value

    if not isinstance(value, str):
        raise ValueError("AI_MODE must be a string.")

    normalized = value.strip().lower()
    try:
        return AIMode(normalized)
    except ValueError as exc:
        valid_modes = ", ".join(mode.value for mode in AIMode)
        raise ValueError(
            f"AI_MODE must be one of: {valid_modes}."
        ) from exc


def normalize_optional_provider_name(
    value: object,
    *,
    field_name: str,
) -> str | None:
    if value is None:
        return None

    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string.")

    normalized = value.strip()
    if not normalized:
        return None

    return normalized
