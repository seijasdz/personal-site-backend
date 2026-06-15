class ArchitectureApplicationError(Exception):
    """Base error for architecture application failures."""


class ArchitectureEntryNotFoundError(ArchitectureApplicationError):
    """Raised when an architecture entry cannot be found."""


class InvalidArchitectureEntryOperationError(ArchitectureApplicationError):
    """Raised when an architecture entry operation violates business rules."""


class MediaReferenceNotFoundError(ArchitectureApplicationError):
    """Raised when a referenced media asset does not exist."""


class TechnologyReferenceNotFoundError(ArchitectureApplicationError):
    """Raised when a referenced technology does not exist."""


class RelatedArchitectureEntryReferenceNotFoundError(ArchitectureApplicationError):
    """Raised when a referenced related architecture entry does not exist."""
