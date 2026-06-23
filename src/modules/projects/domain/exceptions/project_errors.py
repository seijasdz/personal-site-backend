class ProjectError(Exception):
    """Base error for project domain failures."""


class InvalidProjectError(ProjectError):
    """Raised when project data violates domain rules."""


class ProjectAlreadyDeletedError(ProjectError):
    """Raised when a deleted project is mutated."""


class DuplicateProjectSlugError(ProjectError):
    """Raised when slug uniqueness is violated."""


class DuplicateProjectTechnologyError(ProjectError):
    """Raised when duplicate technology assignments are provided."""


class DuplicateProjectGalleryMediaError(ProjectError):
    """Raised when duplicate gallery media assignments are provided."""


class DuplicateRelatedProjectError(ProjectError):
    """Raised when duplicate related project assignments are provided."""


class SelfRelatedProjectError(ProjectError):
    """Raised when a project references itself as related."""


class ProjectNotFoundError(ProjectError):
    """Raised when a project cannot be found."""
