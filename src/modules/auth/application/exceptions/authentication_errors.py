class AuthenticationError(Exception):
    """Base exception for authentication application failures."""


class InvalidCredentialsError(AuthenticationError):
    """Raised when login credentials cannot be verified."""


class InactiveUserError(AuthenticationError):
    """Raised when an inactive user attempts to authenticate."""


class SessionRevokedError(AuthenticationError):
    """Raised when a revoked session is reused."""


class SessionExpiredError(AuthenticationError):
    """Raised when an expired session is reused."""
