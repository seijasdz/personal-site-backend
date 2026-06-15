class CertificationApplicationError(Exception):
    """Base exception for certification application flow failures."""


class CertificationNotFoundError(CertificationApplicationError):
    """Raised when a requested certification does not exist."""


class InvalidCertificationOperationError(CertificationApplicationError):
    """Raised when a certification operation is invalid."""


class MediaReferenceNotFoundError(CertificationApplicationError):
    """Raised when a referenced media asset does not exist."""


class TechnologyReferenceNotFoundError(CertificationApplicationError):
    """Raised when a referenced technology does not exist."""
