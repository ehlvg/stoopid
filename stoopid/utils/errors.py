"""Custom exceptions for Stoopid."""


class StoopidError(Exception):
    """Base exception for all Stoopid errors."""

    pass


class APIError(StoopidError):
    """Base exception for API-related errors."""

    pass


class AuthenticationError(APIError):
    """Raised when API authentication fails."""

    pass


class RateLimitError(APIError):
    """Raised when API rate limit is exceeded."""

    pass


class NetworkError(StoopidError):
    """Raised when network connection fails."""

    pass


class ConfigurationError(StoopidError):
    """Raised when configuration is invalid."""

    pass


class CacheError(StoopidError):
    """Raised when cache operations fail."""

    pass
