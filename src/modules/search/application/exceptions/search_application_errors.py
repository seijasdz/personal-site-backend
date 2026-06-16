class SearchApplicationError(Exception):
    """Base error for search application failures."""


class InvalidSearchQueryError(SearchApplicationError):
    """Raised when search query parameters are invalid."""
