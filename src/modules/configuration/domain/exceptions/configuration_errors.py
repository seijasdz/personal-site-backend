class ConfigurationError(Exception):
    """Base error for configuration domain violations."""


class InvalidSiteSettingsError(ConfigurationError):
    """Raised when site settings invariants are violated."""


class InvalidHomeConfigError(ConfigurationError):
    """Raised when home configuration invariants are violated."""


class InvalidCallToActionError(ConfigurationError):
    """Raised when call-to-action invariants are violated."""
