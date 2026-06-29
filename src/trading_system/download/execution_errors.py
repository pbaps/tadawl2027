"""Provider-neutral historical download execution error records."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping


def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


class ProviderErrorCategory(StrEnum):
    """Provider-neutral error categories shared across adapters."""

    AUTHENTICATION = "authentication"
    CONNECTION = "connection"
    PROVIDER_UNAVAILABLE = "provider_unavailable"
    RATE_LIMIT = "rate_limit"
    UNSUPPORTED_ASSET = "unsupported_asset"
    UNSUPPORTED_TIMEFRAME = "unsupported_timeframe"
    TEMPORARY_FAILURE = "temporary_failure"
    PERMANENT_FAILURE = "permanent_failure"
    DATA_FORMAT = "data_format"
    CHECKSUM_MISMATCH = "checksum_mismatch"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class DownloadExecutionError:
    """Immutable provider-neutral error record for a future execution attempt."""

    error_code: str
    message: str
    retryable: bool
    provider_error_category: ProviderErrorCategory
    occurred_at: datetime
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.error_code:
            raise ValueError("error_code is required")
        if not self.message:
            raise ValueError("message is required")
        _require_utc(self.occurred_at, "occurred_at")
        object.__setattr__(self, "provider_error_category", ProviderErrorCategory(self.provider_error_category))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
