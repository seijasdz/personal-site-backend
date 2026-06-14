class IdentityDomainError(Exception):
    """Base exception for identity domain rule violations."""


class InvalidEmailError(IdentityDomainError):
    """Raised when an email address fails domain validation."""


class InvalidDisplayNameError(IdentityDomainError):
    """Raised when a display name fails domain validation."""


class InvalidPasswordHashError(IdentityDomainError):
    """Raised when a password hash value is invalid."""


class InvalidRefreshTokenHashError(IdentityDomainError):
    """Raised when a refresh token hash value is invalid."""


class UserAlreadyActiveError(IdentityDomainError):
    """Raised when activating a user that is already active."""


class UserAlreadyInactiveError(IdentityDomainError):
    """Raised when deactivating a user that is already inactive."""


class SessionAlreadyRevokedError(IdentityDomainError):
    """Raised when mutating or reusing a revoked session."""


class SessionExpiredError(IdentityDomainError):
    """Raised when mutating or reusing an expired session."""
