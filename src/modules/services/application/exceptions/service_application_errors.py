class ServiceApplicationError(Exception):
    """Base exception for service application flow failures."""


class ServiceNotFoundError(ServiceApplicationError):
    """Raised when a requested service does not exist."""


class DuplicateServiceSlugError(ServiceApplicationError):
    """Raised when service slug uniqueness is violated."""


class InvalidServiceOperationError(ServiceApplicationError):
    """Raised when a service operation is invalid."""
