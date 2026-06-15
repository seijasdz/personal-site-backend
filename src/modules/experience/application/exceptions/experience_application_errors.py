class ExperienceApplicationError(Exception):
    """Base exception for experience application flow failures."""


class ExperienceNotFoundError(ExperienceApplicationError):
    """Raised when a requested experience entry does not exist."""


class InvalidExperienceOperationError(ExperienceApplicationError):
    """Raised when an experience operation is invalid."""


class MediaReferenceNotFoundError(ExperienceApplicationError):
    """Raised when a referenced media asset does not exist."""


class TechnologyReferenceNotFoundError(ExperienceApplicationError):
    """Raised when a referenced technology does not exist."""
