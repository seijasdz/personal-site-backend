class SecurityError(Exception):
    """Base exception for security infrastructure failures."""


class InvalidTokenError(SecurityError):
    """Raised when a token is malformed or cannot be parsed."""


class ExpiredTokenError(InvalidTokenError):
    """Raised when a token has expired."""


class SignatureValidationError(InvalidTokenError):
    """Raised when token signature verification fails."""
