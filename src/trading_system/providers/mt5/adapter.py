"""MetaTrader 5 adapter skeleton.

The class in this module validates the provider SDK foundation by implementing a
concrete adapter shell. It contains no MT5 terminal-package import, terminal
communication, downloader, parsing, caching, authentication, database loading,
or trading logic.
"""

from __future__ import annotations

from typing import Any, Mapping

from trading_system.providers.base import (
    BaseProvider,
    HealthCheckResult,
    HistoricalDownloadRequest,
    ProviderArtifact,
    ProviderCapabilities,
    ProviderMetadata,
    ProviderRuntimeContext,
    SymbolResolution,
    SymbolResolutionRequest,
    TickDownloadRequest,
    TimeframeResolution,
    TimeframeResolutionRequest,
)

from .capabilities import MT5_CONTRACT_VERSION, MT5_PROVIDER_ID, get_mt5_capabilities
from .health import skeleton_health_check
from .symbol_mapper import MT5SymbolMapper
from .timeframe_mapper import MT5TimeframeMapper


class MT5Provider(BaseProvider):
    """Concrete MT5 adapter skeleton conforming to provider contracts."""

    def __init__(
        self,
        *,
        symbol_mapper: MT5SymbolMapper | None = None,
        timeframe_mapper: MT5TimeframeMapper | None = None,
    ) -> None:
        super().__init__(provider_id=MT5_PROVIDER_ID, contract_version=MT5_CONTRACT_VERSION)
        self._symbol_mapper = symbol_mapper or MT5SymbolMapper()
        self._timeframe_mapper = timeframe_mapper or MT5TimeframeMapper()
        self._initialized = False

    @property
    def initialized(self) -> bool:
        """Return whether lifecycle initialization has been called."""

        return self._initialized

    def initialize(self, context: ProviderRuntimeContext) -> None:
        """Mark the skeleton adapter as initialized without terminal allocation."""

        if context.contract_version != self.contract_version:
            raise ValueError("runtime context contract_version does not match provider contract_version")
        self._initialized = True

    def shutdown(self, context: ProviderRuntimeContext) -> None:
        """Mark the skeleton adapter as shut down without terminal communication."""

        if context.contract_version != self.contract_version:
            raise ValueError("runtime context contract_version does not match provider contract_version")
        self._initialized = False

    def health_check(self, scope: Mapping[str, Any] | None = None) -> HealthCheckResult:
        """Return static skeleton health; no terminal health probe is performed."""

        return skeleton_health_check()

    def get_capabilities(self, scope: Mapping[str, Any] | None = None) -> ProviderCapabilities:
        """Return static, provider-declared capabilities."""

        return get_mt5_capabilities()

    def resolve_symbol(self, request: SymbolResolutionRequest) -> SymbolResolution:
        """Resolve symbols through static skeleton mapping infrastructure."""

        return self._symbol_mapper.resolve(request)

    def resolve_timeframe(self, request: TimeframeResolutionRequest) -> TimeframeResolution:
        """Resolve timeframes through static skeleton mapping infrastructure."""

        return self._timeframe_mapper.resolve(request)

    def download_history(self, request: HistoricalDownloadRequest) -> ProviderArtifact:
        """Historical downloads are intentionally not implemented in WO-011."""

        raise NotImplementedError("MT5 historical download is not implemented in WO-011")

    def download_ticks(self, request: TickDownloadRequest) -> ProviderArtifact:
        """Tick downloads are intentionally not implemented in WO-011."""

        raise NotImplementedError("MT5 tick download is not implemented in WO-011")

    def fetch_metadata(self, scope: Mapping[str, Any] | None = None) -> ProviderMetadata:
        """Provider metadata fetching is intentionally not implemented in WO-011."""

        raise NotImplementedError("MT5 metadata fetch is not implemented in WO-011")
