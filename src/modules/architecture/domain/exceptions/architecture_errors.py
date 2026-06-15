class ArchitectureDomainError(Exception):
    """Base error for architecture domain failures."""


class InvalidArchitectureEntryError(ArchitectureDomainError):
    """Raised when architecture entry data violates domain rules."""


class ArchitectureEntryAlreadyDeletedError(ArchitectureDomainError):
    """Raised when a deleted architecture entry is mutated."""


class DuplicateArchitectureEntrySlugError(ArchitectureDomainError):
    """Raised when slug uniqueness is violated."""


class DuplicateArchitectureTechnologyError(ArchitectureDomainError):
    """Raised when duplicate technology assignments are attempted."""


class DuplicateRelatedArchitectureEntryError(ArchitectureDomainError):
    """Raised when duplicate related entry assignments are attempted."""


class SelfRelatedArchitectureEntryError(ArchitectureDomainError):
    """Raised when an entry references itself as related."""
