"""Provider SDK exception hierarchy.

The exceptions in this module normalize provider failures without encoding any
provider-specific behavior. Concrete adapters must translate native provider
errors into these types.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class RetryClass(StrEnum):
    """Retry classification for provider failures."""

    TEMPORARY = "temporary"
    PERMANENT = "permanent"
    RATE_LIMITED = "rate_limited"
    AUTHENTICATION = "authentication"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class ProviderErrorContext:
    """Optional structured context for a provider exception."""

    provider_id: str | None = None
    operation: str | None = None
    asset_id: str | None = None
    timeframe: str | None = None
    retry_after_seconds: int | None = None
    reason_code: str | None = None


class ProviderError(Exception):
    """Base class for all normalized provider errors."""

    retry_class: RetryClass = RetryClass.UNKNOWN

    def __init__(self, message: str, *, context: ProviderErrorContext | None = None) -> None:
        super().__init__(message)
        self.context = context


class AuthenticationError(ProviderError):
    """Credentials are missing, invalid, expired, or unauthorized."""

    retry_class = RetryClass.AUTHENTICATION


class ConnectionError(ProviderError):
    """Transport-level connection failure."""

    retry_class = RetryClass.TEMPORARY


class ProviderUnavailableError(ProviderError):
    """Provider service is unavailable or degraded beyond usable limits."""

    retry_class = RetryClass.TEMPORARY


class RateLimitError(ProviderError):
    """Provider quota or rate limit was exceeded."""

    retry_class = RetryClass.RATE_LIMITED


class UnsupportedAssetError(ProviderError):
    """Requested asset is unsupported by the provider/capability scope."""

    retry_class = RetryClass.PERMANENT


class UnsupportedTimeframeError(ProviderError):
    """Requested timeframe is unsupported by the provider/capability scope."""

    retry_class = RetryClass.PERMANENT


class TemporaryFailure(ProviderError):
    """Recoverable provider failure."""

    retry_class = RetryClass.TEMPORARY


class PermanentFailure(ProviderError):
    """Non-recoverable provider failure until configuration or code changes."""

    retry_class = RetryClass.PERMANENT


class DataFormatError(ProviderError):
    """Provider response shape does not match the expected contract."""

    retry_class = RetryClass.PERMANENT


class ChecksumMismatch(ProviderError):
    """Provider artifact checksum does not match the expected value."""

    retry_class = RetryClass.PERMANENT
