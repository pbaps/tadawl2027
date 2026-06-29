"""Shared Provider SDK Foundation.

WO-009 provides only abstract contracts, immutable shared types, capability
models, health models, mapping types, and normalized exceptions. It does not
include any concrete provider implementation.
"""

from .capabilities import Capability, CapabilitySet, HistoryDepth, ProviderCapabilities
from .exceptions import (
    AuthenticationError,
    ChecksumMismatch,
    ConnectionError,
    DataFormatError,
    PermanentFailure,
    ProviderError,
    ProviderErrorContext,
    ProviderUnavailableError,
    RateLimitError,
    RetryClass,
    TemporaryFailure,
    UnsupportedAssetError,
    UnsupportedTimeframeError,
)
from .health import HealthCheckResult, HealthStatus
from .provider import BaseProvider
from .symbol_mapper import SymbolResolution, SymbolResolutionRequest
from .timeframe_mapper import TimeframeResolution, TimeframeResolutionRequest
from .types import (
    ArtifactKind,
    DateTimeRange,
    HistoricalDownloadRequest,
    ProviderArtifact,
    ProviderMetadata,
    ProviderRuntimeContext,
    ResolutionStatus,
    TickDownloadRequest,
)

__all__ = [
    "ArtifactKind",
    "AuthenticationError",
    "BaseProvider",
    "Capability",
    "CapabilitySet",
    "ChecksumMismatch",
    "ConnectionError",
    "DataFormatError",
    "DateTimeRange",
    "HealthCheckResult",
    "HealthStatus",
    "HistoricalDownloadRequest",
    "HistoryDepth",
    "PermanentFailure",
    "ProviderArtifact",
    "ProviderCapabilities",
    "ProviderError",
    "ProviderErrorContext",
    "ProviderMetadata",
    "ProviderRuntimeContext",
    "ProviderUnavailableError",
    "RateLimitError",
    "ResolutionStatus",
    "RetryClass",
    "SymbolResolution",
    "SymbolResolutionRequest",
    "TemporaryFailure",
    "TickDownloadRequest",
    "TimeframeResolution",
    "TimeframeResolutionRequest",
    "UnsupportedAssetError",
    "UnsupportedTimeframeError",
]
