def normalize_optional_uuid(value: object) -> object:
    if value == "":
        return None
    return value
