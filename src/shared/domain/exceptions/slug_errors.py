class SlugDomainError(Exception):
    """Base exception for slug domain rule violations."""


class InvalidSlugError(SlugDomainError):
    """Raised when a slug value fails domain validation."""
