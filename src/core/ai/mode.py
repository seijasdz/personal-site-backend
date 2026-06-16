from enum import StrEnum


class AIMode(StrEnum):
    DISABLED = "disabled"
    MOCK = "mock"
    LOCAL = "local"
    CLOUD = "cloud"
