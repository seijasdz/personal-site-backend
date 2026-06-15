class AiShowcaseDomainError(Exception):
    """Base error for AI showcase domain failures."""


class InvalidAiShowcaseEntryError(AiShowcaseDomainError):
    """Raised when AI showcase entry data violates domain rules."""


class AiShowcaseEntryAlreadyDeletedError(AiShowcaseDomainError):
    """Raised when a deleted AI showcase entry is mutated."""


class DuplicateAiShowcaseEntrySlugError(AiShowcaseDomainError):
    """Raised when slug uniqueness is violated."""


class DuplicateAiShowcaseTechnologyError(AiShowcaseDomainError):
    """Raised when duplicate technology assignments are attempted."""


class DuplicateRelatedAiShowcaseEntryError(AiShowcaseDomainError):
    """Raised when duplicate related entry assignments are attempted."""


class SelfRelatedAiShowcaseEntryError(AiShowcaseDomainError):
    """Raised when an entry references itself as related."""
