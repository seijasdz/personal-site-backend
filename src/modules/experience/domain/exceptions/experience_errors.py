class ExperienceDomainError(Exception):
    """Base exception for experience domain rule violations."""


class InvalidExperienceError(ExperienceDomainError):
    """Raised when experience data fails domain validation."""


class DuplicateExperienceTechnologyError(ExperienceDomainError):
    """Raised when duplicate technologies are assigned to the same entry."""


class ExperienceNotFoundError(ExperienceDomainError):
    """Raised when an experience entry cannot be found in domain context."""
