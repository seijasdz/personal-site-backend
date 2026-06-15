class TechnologyApplicationError(Exception):
    """Base exception for technology application flow failures."""


class TechnologyNotFoundError(TechnologyApplicationError):
    """Raised when a requested technology does not exist."""


class DuplicateTechnologySlugError(TechnologyApplicationError):
    """Raised when technology slug uniqueness is violated."""


class DuplicateTechnologyNameError(TechnologyApplicationError):
    """Raised when technology name uniqueness is violated."""


class InvalidTechnologyOperationError(TechnologyApplicationError):
    """Raised when a technology operation is invalid."""


class MediaReferenceNotFoundError(TechnologyApplicationError):
    """Raised when a referenced media asset does not exist."""
