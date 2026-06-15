import json
from typing import Annotated, Any

from pydantic import BeforeValidator

INVALID_JSON_OBJECT_MESSAGE = "Field must be valid JSON object."
INVALID_JSON_MESSAGE = "Field must be valid JSON."


def parse_optional_json_object(value: object) -> dict[str, Any] | None:
    if value is None:
        return None
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        if not value.strip():
            return None
        try:
            parsed = json.loads(value)
        except json.JSONDecodeError as error:
            raise ValueError(INVALID_JSON_MESSAGE) from error
        if not isinstance(parsed, dict):
            raise ValueError(INVALID_JSON_OBJECT_MESSAGE)
        return parsed
    raise ValueError(INVALID_JSON_OBJECT_MESSAGE)


OptionalJsonObjectForm = Annotated[
    dict[str, Any] | None,
    BeforeValidator(parse_optional_json_object),
]
