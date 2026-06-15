class TechnologyDomainError(Exception):
    """Base exception for technology domain rule violations."""


class InvalidTechnologyError(TechnologyDomainError):
    """Raised when technology data fails domain validation."""


class TechnologyAlreadyDeletedError(TechnologyDomainError):
    """Raised when a soft-deleted technology is deleted again."""


class DuplicateTechnologySlugError(TechnologyDomainError):
    """Raised when a technology slug violates uniqueness."""


class DuplicateTechnologyNameError(TechnologyDomainError):
    """Raised when a technology name violates uniqueness."""


class TechnologyNotFoundError(TechnologyDomainError):
    """Raised when a technology aggregate cannot be found in domain context."""
