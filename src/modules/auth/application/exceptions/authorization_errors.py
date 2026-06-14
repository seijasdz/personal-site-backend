class AuthorizationDeniedError(Exception):
    """Raised when an authorization request is denied."""


class InsufficientRoleError(AuthorizationDeniedError):
    """Raised when a subject role does not satisfy the required role."""
