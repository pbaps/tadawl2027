"""Dukascopy adapter with WO-020 minimal historical request path.

The class remains provider-contract focused. It supports one controlled
metadata-only historical path through an injected transport client and still
contains no bulk downloader, parsing, caching, archive writing, database
loading, or trading logic.
"""

from __future__ import annotations

from typing import Any, Mapping

from datetime import UTC, datetime, timedelta

from trading_system.providers.base import (
    ArtifactKind,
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
from trading_system.providers.base.exceptions import ProviderUnavailableError

from .capabilities import DUKASCOPY_CONTRACT_VERSION, DUKASCOPY_PROVIDER_ID, get_dukascopy_capabilities
from .client import DukascopyClient
from .errors import DukascopyUnsupportedSymbolError, DukascopyUnsupportedTimeframeError
from .health import skeleton_health_check
from .symbol_mapper import DukascopySymbolMapper
from .timeframe_mapper import DukascopyTimeframeMapper


class DukascopyProvider(BaseProvider):
    """Concrete Dukascopy adapter skeleton conforming to provider contracts."""

    def __init__(
        self,
        *,
        symbol_mapper: DukascopySymbolMapper | None = None,
        timeframe_mapper: DukascopyTimeframeMapper | None = None,
        client: DukascopyClient | None = None,
    ) -> None:
        super().__init__(provider_id=DUKASCOPY_PROVIDER_ID, contract_version=DUKASCOPY_CONTRACT_VERSION)
        self._symbol_mapper = symbol_mapper or DukascopySymbolMapper()
        self._timeframe_mapper = timeframe_mapper or DukascopyTimeframeMapper()
        self._client = client
        self._initialized = False

    @property
    def initialized(self) -> bool:
        """Return whether lifecycle initialization has been called."""

        return self._initialized

    def initialize(self, context: ProviderRuntimeContext) -> None:
        """Mark the skeleton adapter as initialized without allocating resources."""

        if context.contract_version != self.contract_version:
            raise ValueError("runtime context contract_version does not match provider contract_version")
        self._initialized = True

    def shutdown(self, context: ProviderRuntimeContext) -> None:
        """Mark the skeleton adapter as shut down without releasing external resources."""

        if context.contract_version != self.contract_version:
            raise ValueError("runtime context contract_version does not match provider contract_version")
        self._initialized = False

    def health_check(self, scope: Mapping[str, Any] | None = None) -> HealthCheckResult:
        """Return static skeleton health; no external health probe is performed."""

        return skeleton_health_check()

    def get_capabilities(self, scope: Mapping[str, Any] | None = None) -> ProviderCapabilities:
        """Return static, provider-declared capabilities."""

        return get_dukascopy_capabilities()

    def resolve_symbol(self, request: SymbolResolutionRequest) -> SymbolResolution:
        """Resolve symbols through static skeleton mapping infrastructure."""

        return self._symbol_mapper.resolve(request)

    def resolve_timeframe(self, request: TimeframeResolutionRequest) -> TimeframeResolution:
        """Resolve timeframes through static skeleton mapping infrastructure."""

        return self._timeframe_mapper.resolve(request)

    def download_history(self, request: HistoricalDownloadRequest) -> ProviderArtifact:
        """Execute one minimal metadata-only historical request path.

        WO-020 supports only a controlled EURUSD/1m path over a date range not
        exceeding one day. The method delegates transport to an injected
        DukascopyClient, does not parse response bytes, and returns only logical
        ProviderArtifact metadata.
        """

        self._validate_minimal_history_request(request)
        if self._client is None:
            raise ProviderUnavailableError("Dukascopy transport is not configured for minimal download")
        transport_request = self._client.build_history_request(
            provider_symbol=request.provider_symbol,
            timeframe=request.timeframe,
            start_time=request.time_range.start,
            end_time=request.time_range.end,
            metadata={"contract_version": request.contract_version},
        )
        response = self._client.send_history_request(transport_request)
        created_at = datetime.now(UTC)
        return ProviderArtifact(
            artifact_id=(
                f"dukascopy-{request.provider_symbol}-{request.timeframe}-"
                f"{request.time_range.start.strftime('%Y%m%d%H%M%S')}"
            ),
            provider_id=self.provider_id,
            kind=ArtifactKind.RAW_CANDLE_HISTORY,
            uri=(
                "dukascopy://raw/"
                f"{request.provider_symbol}/{request.timeframe}/"
                f"{request.time_range.start:%Y/%m/%d}"
            ),
            checksum=None,
            created_at=created_at,
            metadata={
                "artifact_format": "binary",
                "artifact_category": "minimal_historical_response",
                "provider_symbol": request.provider_symbol,
                "timeframe": request.timeframe,
                "content_length": len(response.content),
                "source_request_url": transport_request.url,
                "checksum_status": "not_available",
                "scope": "WO-020 minimal controlled path",
            },
        )

    @staticmethod
    def _validate_minimal_history_request(request: HistoricalDownloadRequest) -> None:
        if request.provider_symbol != "EURUSD":
            raise DukascopyUnsupportedSymbolError("WO-020 minimal path supports only EURUSD")
        if request.timeframe != "1m":
            raise DukascopyUnsupportedTimeframeError("WO-020 minimal path supports only 1m candles")
        if request.time_range.end - request.time_range.start > timedelta(days=1):
            raise DukascopyUnsupportedTimeframeError("WO-020 minimal path supports at most one day per request")

    def download_ticks(self, request: TickDownloadRequest) -> ProviderArtifact:
        """Tick downloads are intentionally not implemented in WO-010."""

        raise NotImplementedError("Dukascopy tick download is not implemented in WO-010")

    def fetch_metadata(self, scope: Mapping[str, Any] | None = None) -> ProviderMetadata:
        """Provider metadata fetching is intentionally not implemented in WO-010."""

        raise NotImplementedError("Dukascopy metadata fetch is not implemented in WO-010")
