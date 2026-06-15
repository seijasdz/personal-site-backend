class AiShowcaseApplicationError(Exception):
    """Base error for AI showcase application failures."""


class AiShowcaseEntryNotFoundError(AiShowcaseApplicationError):
    """Raised when an AI showcase entry cannot be found."""


class InvalidAiShowcaseEntryOperationError(AiShowcaseApplicationError):
    """Raised when an AI showcase entry operation violates business rules."""


class MediaReferenceNotFoundError(AiShowcaseApplicationError):
    """Raised when a referenced media asset does not exist."""


class TechnologyReferenceNotFoundError(AiShowcaseApplicationError):
    """Raised when a referenced technology does not exist."""


class RelatedAiShowcaseEntryReferenceNotFoundError(AiShowcaseApplicationError):
    """Raised when a referenced related AI showcase entry does not exist."""
