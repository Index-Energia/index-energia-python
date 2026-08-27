from __future__ import annotations

from typing import Any


class IndexEnergiaError(Exception):
    """Base exception for all SDK errors."""


class ConfigurationError(IndexEnergiaError):
    """Raised when the client configuration is incomplete or invalid."""


class DataConversionError(IndexEnergiaError):
    """Raised when a response cannot be converted without losing structure."""


class MissingOptionalDependencyError(IndexEnergiaError, ImportError):
    """Raised when an optional data dependency is not installed."""


class UnsupportedApiVersionError(IndexEnergiaError, ValueError):
    """Raised when an endpoint does not support the requested API version."""


class ApiError(IndexEnergiaError):
    """Error returned by the Index Energia Developers API."""

    def __init__(
        self,
        detail: str,
        *,
        status_code: int,
        code: str | None = None,
        request_id: str | None = None,
        response_data: Any = None,
    ) -> None:
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code
        self.code = code
        self.request_id = request_id
        self.response_data = response_data


class BadRequestError(ApiError):
    pass


class AuthenticationError(ApiError):
    pass


class AuthorizationError(ApiError):
    pass


class NotFoundError(ApiError):
    pass


class ValidationError(ApiError):
    pass


class RateLimitError(ApiError):
    pass


class ServerError(ApiError):
    pass


class ResponseValidationError(IndexEnergiaError):
    """Raised when the API response does not match the documented contract."""
