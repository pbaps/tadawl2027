"""Tests for WO-018 provider execution bridge."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any, Mapping

from trading_system.download.execution_bridge import ProviderExecutionBridge
from trading_system.download.execution_bridge_events import BridgeEventType
from trading_system.download.execution_contract import DownloadExecutionRequest
from trading_system.download.execution_errors import ProviderErrorCategory
from trading_system.download.execution_status import DownloadExecutionStatus
from trading_system.providers.base.capabilities import Capability, CapabilitySet, ProviderCapabilities
from trading_system.providers.base.exceptions import RateLimitError, UnsupportedAssetError
from trading_system.providers.base.health import HealthCheckResult, HealthStatus
from trading_system.providers.base.provider import BaseProvider
from trading_system.providers.base.symbol_mapper import SymbolResolution, SymbolResolutionRequest
from trading_system.providers.base.timeframe_mapper import TimeframeResolution, TimeframeResolutionRequest
from trading_system.providers.base.types import (
    ArtifactKind,
    HistoricalDownloadRequest,
    ProviderArtifact,
    ProviderMetadata,
    ProviderRuntimeContext,
    ResolutionStatus,
    TickDownloadRequest,
)

NOW = datetime(2026, 6, 28, 12, 0, tzinfo=UTC)
START = datetime(2026, 1, 1, tzinfo=UTC)
END = datetime(2026, 1, 2, tzinfo=UTC)
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def make_request(provider: str = "fake") -> DownloadExecutionRequest:
    return DownloadExecutionRequest(
        job_id="job-bridge-1",
        provider=provider,
        asset_id="EUR_USD",
        canonical_symbol="EUR/USD",
        provider_symbol="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        requested_at=NOW,
        contract_version="1.0",
    )


class FakeProvider(BaseProvider):
    """Contract-compatible fake provider used only by bridge tests."""

    def __init__(self, *, mode: str = "success") -> None:
        super().__init__(provider_id="fake", contract_version="1.0")
        self.mode = mode
        self.history_requests: list[HistoricalDownloadRequest] = []

    def initialize(self, context: ProviderRuntimeContext) -> None:
        return None

    def shutdown(self, context: ProviderRuntimeContext) -> None:
        return None

    def health_check(self, scope: Mapping[str, Any] | None = None) -> HealthCheckResult:
        return HealthCheckResult(provider_id=self.provider_id, status=HealthStatus.HEALTHY, checked_at=NOW)

    def get_capabilities(self, scope: Mapping[str, Any] | None = None) -> ProviderCapabilities:
        return ProviderCapabilities(
            provider_id=self.provider_id,
            contract_version=self.contract_version,
            capabilities=CapabilitySet(frozenset({Capability.HISTORICAL_CANDLES, Capability.MINUTE_HISTORY})),
            supported_asset_classes=frozenset({"forex"}),
            supported_timeframes=frozenset({"1m"}),
        )

    def resolve_symbol(self, request: SymbolResolutionRequest) -> SymbolResolution:
        return SymbolResolution(
            provider_id=self.provider_id,
            asset_id=request.asset_id,
            canonical_symbol=request.canonical_symbol,
            status=ResolutionStatus.RESOLVED,
            provider_symbol="EURUSD",
            confidence=1.0,
        )

    def resolve_timeframe(self, request: TimeframeResolutionRequest) -> TimeframeResolution:
        return TimeframeResolution(
            provider_id=self.provider_id,
            canonical_timeframe=request.canonical_timeframe,
            status=ResolutionStatus.RESOLVED,
            native_timeframe=request.canonical_timeframe,
        )

    def download_history(self, request: HistoricalDownloadRequest) -> ProviderArtifact:
        self.history_requests.append(request)
        if self.mode == "not_implemented":
            raise NotImplementedError("history execution not implemented")
        if self.mode == "rate_limit":
            raise RateLimitError("rate limited")
        if self.mode == "unsupported_asset":
            raise UnsupportedAssetError("unsupported asset")
        return ProviderArtifact(
            artifact_id="artifact-bridge-1",
            provider_id=self.provider_id,
            kind=ArtifactKind.RAW_CANDLE_HISTORY,
            uri="raw/fake/EUR_USD/1m/2026-01-01.csv",
            checksum="sha256:abc123",
            created_at=NOW + timedelta(seconds=2),
        )

    def download_ticks(self, request: TickDownloadRequest) -> ProviderArtifact:
        raise NotImplementedError("tick execution is outside this bridge test")

    def fetch_metadata(self, scope: Mapping[str, Any] | None = None) -> ProviderMetadata:
        return ProviderMetadata(
            provider_id=self.provider_id,
            provider_name="Fake Provider",
            provider_version="test",
            contract_version=self.contract_version,
            timezone="UTC",
        )


def test_bridge_accepts_base_provider_compatible_provider() -> None:
    provider = FakeProvider()

    assert isinstance(provider, BaseProvider)
    assert provider.provider_id == "fake"


def test_successful_fake_provider_returns_success_result() -> None:
    bridge = ProviderExecutionBridge()
    provider = FakeProvider()

    result = bridge.execute_history(make_request(), provider, started_at=NOW, completed_at=NOW + timedelta(seconds=2))

    assert result.status is DownloadExecutionStatus.SUCCEEDED
    assert result.job_id == "job-bridge-1"
    assert result.provider == "fake"
    assert len(result.artifacts) == 1
    assert result.artifacts[0].artifact_id == "artifact-bridge-1"
    assert provider.history_requests[0].provider_symbol == "EURUSD"
    assert [event.event_type for event in bridge.events] == [
        BridgeEventType.EXECUTION_STARTED,
        BridgeEventType.EXECUTION_COMPLETED,
    ]


def test_not_implemented_becomes_failed_result_and_event() -> None:
    bridge = ProviderExecutionBridge()
    provider = FakeProvider(mode="not_implemented")

    result = bridge.execute_history(make_request(), provider, started_at=NOW, completed_at=NOW + timedelta(seconds=1))

    assert result.status is DownloadExecutionStatus.FAILED
    assert result.error is not None
    assert result.error.error_code == "PROVIDER_NOT_IMPLEMENTED"
    assert result.error.retryable is False
    assert result.error.provider_error_category is ProviderErrorCategory.PERMANENT_FAILURE
    assert [event.event_type for event in bridge.events] == [
        BridgeEventType.EXECUTION_STARTED,
        BridgeEventType.PROVIDER_NOT_IMPLEMENTED,
    ]


def test_provider_exceptions_become_failed_results() -> None:
    bridge = ProviderExecutionBridge()
    provider = FakeProvider(mode="rate_limit")

    result = bridge.execute_history(make_request(), provider, started_at=NOW, completed_at=NOW + timedelta(seconds=1))

    assert result.status is DownloadExecutionStatus.FAILED
    assert result.error is not None
    assert result.error.provider_error_category is ProviderErrorCategory.RATE_LIMIT
    assert result.error.retryable is True
    assert bridge.events[-1].event_type is BridgeEventType.EXECUTION_FAILED


def test_permanent_provider_exception_is_not_retryable() -> None:
    bridge = ProviderExecutionBridge()
    provider = FakeProvider(mode="unsupported_asset")

    result = bridge.execute_history(make_request(), provider, started_at=NOW, completed_at=NOW + timedelta(seconds=1))

    assert result.status is DownloadExecutionStatus.FAILED
    assert result.error is not None
    assert result.error.provider_error_category is ProviderErrorCategory.UNSUPPORTED_ASSET
    assert result.error.retryable is False


def test_bridge_rejects_provider_request_mismatch() -> None:
    bridge = ProviderExecutionBridge()
    provider = FakeProvider()

    try:
        bridge.execute_history(make_request(provider="other"), provider)
    except ValueError as exc:
        assert "provider.provider_id" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("expected provider mismatch to fail")


def test_execution_bridge_sources_contain_no_forbidden_integrations() -> None:
    forbidden = (
        "import requests",
        "from requests",
        "import httpx",
        "from httpx",
        "import aiohttp",
        "from aiohttp",
        "import MetaTrader5",
        "import yfinance",
        "import yahooquery",
        "import psycopg",
        "import psycopg2",
        "import threading",
        "import multiprocessing",
        "pandas.read_csv",
        "pyarrow",
        "sqlalchemy.create_engine",
        "builtins.open",
        "Path.write_text",
        "Path.write_bytes",
    )
    files = [
        PROJECT_ROOT / "src" / "trading_system" / "download" / "execution_bridge.py",
        PROJECT_ROOT / "src" / "trading_system" / "download" / "execution_bridge_events.py",
    ]
    combined = "\n".join(path.read_text(encoding="utf-8") for path in files)

    for token in forbidden:
        assert token not in combined, f"Forbidden token {token!r} found in execution bridge sources"


def test_bridge_event_snapshots_are_immutable() -> None:
    bridge = ProviderExecutionBridge()
    provider = FakeProvider()

    bridge.execute_history(make_request(), provider, started_at=NOW, completed_at=NOW + timedelta(seconds=2))
    event = bridge.events[0]

    try:
        event.provider = "other"  # type: ignore[misc]
    except Exception as exc:
        assert exc.__class__.__name__ == "FrozenInstanceError"
    else:  # pragma: no cover
        raise AssertionError("expected bridge event mutation to fail")
