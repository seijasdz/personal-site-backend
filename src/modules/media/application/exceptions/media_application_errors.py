class MediaApplicationError(Exception):
    """Base exception for media application flow failures."""


class MediaNotFoundError(MediaApplicationError):
    """Raised when a requested media asset does not exist."""


class DuplicateMediaError(MediaApplicationError):
    """Raised when media persistence violates checksum uniqueness."""


class MediaUploadError(MediaApplicationError):
    """Raised when a media upload cannot be completed."""


class InvalidMediaOperationError(MediaApplicationError):
    """Raised when a media lifecycle operation violates business rules."""
