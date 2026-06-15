class ServiceDomainError(Exception):
    """Base exception for service domain rule violations."""


class InvalidServiceError(ServiceDomainError):
    """Raised when service data fails domain validation."""


class DuplicateServiceSlugError(ServiceDomainError):
    """Raised when a service slug violates uniqueness."""


class ServiceNotFoundError(ServiceDomainError):
    """Raised when a service aggregate cannot be found in domain context."""
