class CertificationDomainError(Exception):
    """Base exception for certification domain rule violations."""


class InvalidCertificationError(CertificationDomainError):
    """Raised when certification data fails domain validation."""


class DuplicateCertificationSlugError(CertificationDomainError):
    """Raised when a certification slug violates uniqueness."""


class DuplicateCertificationTechnologyError(CertificationDomainError):
    """Raised when duplicate technologies are assigned to the same certification."""


class CertificationNotFoundError(CertificationDomainError):
    """Raised when a certification cannot be found in domain context."""
