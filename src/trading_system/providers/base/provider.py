"""Abstract provider interface for the shared Provider SDK Foundation."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Mapping, Any

from .capabilities import ProviderCapabilities
from .health import HealthCheckResult
from .symbol_mapper import SymbolResolution, SymbolResolutionRequest
from .timeframe_mapper import TimeframeResolution, TimeframeResolutionRequest
from .types import (
    HistoricalDownloadRequest,
    ProviderArtifact,
    ProviderMetadata,
    ProviderRuntimeContext,
    TickDownloadRequest,
)


class BaseProvider(ABC):
    """Contract-first abstract base class for market data providers.

    The class defines only the shared interface. It intentionally contains no
    API calls, no download logic, no parsing, no provider-specific branching,
    no database loading, and no trading logic.
    """

    provider_id: str
    contract_version: str

    def __init__(self, *, provider_id: str, contract_version: str) -> None:
        self.provider_id = provider_id
        self.contract_version = contract_version

    @abstractmethod
    def initialize(self, context: ProviderRuntimeContext) -> None:
        """Prepare provider-owned resources for a run."""

    @abstractmethod
    def shutdown(self, context: ProviderRuntimeContext) -> None:
        """Release provider-owned resources for a run."""

    @abstractmethod
    def health_check(self, scope: Mapping[str, Any] | None = None) -> HealthCheckResult:
        """Return provider health without downloading market data."""

    @abstractmethod
    def get_capabilities(self, scope: Mapping[str, Any] | None = None) -> ProviderCapabilities:
        """Return provider-independent capabilities."""

    @abstractmethod
    def resolve_symbol(self, request: SymbolResolutionRequest) -> SymbolResolution:
        """Resolve a canonical asset into a provider-native symbol."""

    @abstractmethod
    def resolve_timeframe(self, request: TimeframeResolutionRequest) -> TimeframeResolution:
        """Resolve a canonical timeframe into a provider-native timeframe."""

    @abstractmethod
    def download_history(self, request: HistoricalDownloadRequest) -> ProviderArtifact:
        """Return a reference to historical candle data.

        Implementations remain future work. This abstract method must not be
        implemented in WO-009.
        """

    @abstractmethod
    def download_ticks(self, request: TickDownloadRequest) -> ProviderArtifact:
        """Return a reference to historical tick data.

        Implementations remain future work. This abstract method must not be
        implemented in WO-009.
        """

    @abstractmethod
    def fetch_metadata(self, scope: Mapping[str, Any] | None = None) -> ProviderMetadata:
        """Return provider metadata for auditability and reproducibility."""
