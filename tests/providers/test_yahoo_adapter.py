"""Yahoo Finance adapter skeleton tests for WO-012."""

from __future__ import annotations

import inspect
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from trading_system.providers.base import (
    BaseProvider,
    Capability,
    DateTimeRange,
    HealthStatus,
    HistoricalDownloadRequest,
    ProviderRuntimeContext,
    ResolutionStatus,
    SymbolResolutionRequest,
    TickDownloadRequest,
    TimeframeResolutionRequest,
)
from trading_system.providers.yahoo import YAHOO_PROVIDER_ID, YahooFinanceProvider
from trading_system.providers.yahoo.capabilities import get_yahoo_capabilities
from trading_system.providers.yahoo.symbol_mapper import YahooSymbolMapper
from trading_system.providers.yahoo.timeframe_mapper import YahooTimeframeMapper


def test_yahoo_provider_inherits_base_provider_and_is_concrete() -> None:
    assert issubclass(YahooFinanceProvider, BaseProvider)
    assert not inspect.isabstract(YahooFinanceProvider)
    provider = YahooFinanceProvider()
    assert isinstance(provider, BaseProvider)
    assert provider.provider_id == "yahoo"


def test_yahoo_provider_resolves_complete_interface() -> None:
    expected_methods = {
        "initialize",
        "shutdown",
        "health_check",
        "get_capabilities",
        "resolve_symbol",
        "resolve_timeframe",
        "download_history",
        "download_ticks",
        "fetch_metadata",
    }
    provider = YahooFinanceProvider()
    for method_name in expected_methods:
        assert callable(getattr(provider, method_name))


def test_yahoo_capability_declaration_is_static_and_provider_scoped() -> None:
    capabilities = get_yahoo_capabilities()
    assert capabilities.provider_id == YAHOO_PROVIDER_ID
    assert capabilities.supports_all(Capability.HISTORICAL_CANDLES)
    assert capabilities.supports_all(Capability.SYMBOL_SEARCH, Capability.CORPORATE_ACTIONS)
    assert not capabilities.supports_all(Capability.TICK_DATA)
    assert "us_stocks" in capabilities.supported_asset_classes
    assert "1d" in capabilities.supported_timeframes
    assert capabilities.metadata["source"] == "WO-012 static skeleton declaration"
    assert capabilities.metadata["stability"] == "Provisional"


def test_symbol_mapper_resolves_representative_mapping_only() -> None:
    mapper = YahooSymbolMapper()
    resolved = mapper.resolve(
        SymbolResolutionRequest(
            asset_id="BTC_USD",
            canonical_symbol="BTC/USD",
            asset_class="crypto",
            provider_id="yahoo",
        )
    )
    assert resolved.status == ResolutionStatus.RESOLVED
    assert resolved.provider_symbol == "BTC-USD"

    unmapped = mapper.resolve(
        SymbolResolutionRequest(
            asset_id="AUD_NZD",
            canonical_symbol="AUD/NZD",
            asset_class="forex",
            provider_id="yahoo",
        )
    )
    assert unmapped.status == ResolutionStatus.UNMAPPED
    assert unmapped.provider_symbol is None


def test_symbol_mapper_rejects_wrong_provider_scope() -> None:
    mapper = YahooSymbolMapper()
    result = mapper.resolve(
        SymbolResolutionRequest(
            asset_id="AAPL",
            canonical_symbol="AAPL",
            asset_class="us_stocks",
            provider_id="mt5",
        )
    )
    assert result.status == ResolutionStatus.UNSUPPORTED


def test_timeframe_mapper_resolves_native_and_unsupported_cases() -> None:
    mapper = YahooTimeframeMapper()
    resolved = mapper.resolve(
        TimeframeResolutionRequest(
            provider_id="yahoo",
            asset_id="AAPL",
            provider_symbol="AAPL",
            canonical_timeframe="1d",
        )
    )
    assert resolved.status == ResolutionStatus.RESOLVED
    assert resolved.native_timeframe == "1d"

    weekly = mapper.resolve(
        TimeframeResolutionRequest(
            provider_id="yahoo",
            asset_id="AAPL",
            provider_symbol="AAPL",
            canonical_timeframe="1w",
        )
    )
    assert weekly.status == ResolutionStatus.RESOLVED
    assert weekly.native_timeframe == "1wk"

    tick = mapper.resolve(
        TimeframeResolutionRequest(
            provider_id="yahoo",
            asset_id="AAPL",
            provider_symbol="AAPL",
            canonical_timeframe="tick",
        )
    )
    assert tick.status == ResolutionStatus.UNSUPPORTED

    unsupported = mapper.resolve(
        TimeframeResolutionRequest(
            provider_id="yahoo",
            asset_id="AAPL",
            provider_symbol="AAPL",
            canonical_timeframe="2m",
        )
    )
    assert unsupported.status == ResolutionStatus.UNSUPPORTED


def test_lifecycle_and_static_health_do_not_contact_remote_service() -> None:
    provider = YahooFinanceProvider()
    context = ProviderRuntimeContext(
        run_id="run-1",
        contract_version=provider.contract_version,
        requested_at=datetime.now(UTC),
    )
    assert provider.initialized is False
    provider.initialize(context)
    assert provider.initialized is True
    health = provider.health_check()
    assert health.provider_id == "yahoo"
    assert health.status == HealthStatus.DEGRADED
    assert health.details["external_communication"] is False
    provider.shutdown(context)
    assert provider.initialized is False


def test_external_communication_methods_raise_not_implemented() -> None:
    provider = YahooFinanceProvider()
    start = datetime(2026, 1, 1, tzinfo=UTC)
    time_range = DateTimeRange(start=start, end=start + timedelta(hours=1))
    history_request = HistoricalDownloadRequest(
        asset_id="AAPL",
        canonical_symbol="AAPL",
        provider_symbol="AAPL",
        timeframe="1d",
        time_range=time_range,
        contract_version="market-data-contract-v1.0",
    )
    tick_request = TickDownloadRequest(
        asset_id="AAPL",
        canonical_symbol="AAPL",
        provider_symbol="AAPL",
        time_range=time_range,
        contract_version="market-data-contract-v1.0",
    )
    with pytest.raises(NotImplementedError):
        provider.download_history(history_request)
    with pytest.raises(NotImplementedError):
        provider.download_ticks(tick_request)
    with pytest.raises(NotImplementedError):
        provider.fetch_metadata()


def test_yahoo_client_packages_are_not_imported_by_adapter() -> None:
    forbidden_tokens = {
        "import yfinance",
        "from yfinance",
        "import yahooquery",
        "from yahooquery",
        "download(",
        "Ticker(",
    }
    for path in Path("src/trading_system/providers/yahoo").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for token in forbidden_tokens:
            assert token not in text, f"Forbidden token {token!r} found in {path}"


def test_no_forbidden_runtime_features_in_yahoo_skeleton() -> None:
    forbidden_tokens = {
        "import requests",
        "from requests",
        "import httpx",
        "from httpx",
        "import aiohttp",
        "from aiohttp",
        "urllib.request",
        "socket",
        "pandas.read_csv",
        "pyarrow",
        "parquet",
        "sqlalchemy.create_engine",
        "psycopg",
        "COPY ",
        "UPSERT",
        "MetaTrader5",
    }
    for path in Path("src/trading_system/providers/yahoo").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for token in forbidden_tokens:
            assert token not in text, f"Forbidden token {token!r} found in {path}"
