class ProjectApplicationError(Exception):
    """Base error for project application failures."""


class ProjectNotFoundError(ProjectApplicationError):
    """Raised when a project cannot be found."""


class InvalidProjectOperationError(ProjectApplicationError):
    """Raised when a project operation violates business rules."""


class MediaReferenceNotFoundError(ProjectApplicationError):
    """Raised when a referenced media asset does not exist."""


class TechnologyReferenceNotFoundError(ProjectApplicationError):
    """Raised when a referenced technology does not exist."""


class RelatedProjectReferenceNotFoundError(ProjectApplicationError):
    """Raised when a referenced related project does not exist."""
