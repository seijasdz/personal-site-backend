class MediaDomainError(Exception):
    """Base exception for media domain rule violations."""


class InvalidMediaAssetError(MediaDomainError):
    """Raised when media asset data fails domain validation."""


class MediaAssetAlreadyDeletedError(MediaDomainError):
    """Raised when a soft-deleted media asset is deleted again."""


class DuplicateMediaChecksumError(MediaDomainError):
    """Raised when a media asset checksum violates uniqueness."""
