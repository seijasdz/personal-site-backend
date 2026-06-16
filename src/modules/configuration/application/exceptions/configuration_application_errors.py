class ConfigurationApplicationError(Exception):
    """Base error for configuration application failures."""


class SiteSettingsNotFoundError(ConfigurationApplicationError):
    """Raised when site settings have not been initialized."""


class HomeConfigNotFoundError(ConfigurationApplicationError):
    """Raised when home configuration has not been initialized."""


class InvalidSiteSettingsOperationError(ConfigurationApplicationError):
    """Raised when site settings update violates domain rules."""


class InvalidHomeConfigOperationError(ConfigurationApplicationError):
    """Raised when home configuration update violates domain rules."""


class MediaReferenceNotFoundError(ConfigurationApplicationError):
    """Raised when referenced media asset does not exist."""
