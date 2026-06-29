"""MT5 adapter skeleton tests for WO-011."""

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
from trading_system.providers.mt5 import MT5_PROVIDER_ID, MT5Provider
from trading_system.providers.mt5.capabilities import get_mt5_capabilities
from trading_system.providers.mt5.symbol_mapper import MT5SymbolMapper
from trading_system.providers.mt5.timeframe_mapper import MT5TimeframeMapper


def test_mt5_provider_inherits_base_provider_and_is_concrete() -> None:
    assert issubclass(MT5Provider, BaseProvider)
    assert not inspect.isabstract(MT5Provider)
    provider = MT5Provider()
    assert isinstance(provider, BaseProvider)
    assert provider.provider_id == "mt5"


def test_mt5_provider_resolves_complete_interface() -> None:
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
    provider = MT5Provider()
    for method_name in expected_methods:
        assert callable(getattr(provider, method_name))


def test_mt5_capability_declaration_is_static_and_provider_scoped() -> None:
    capabilities = get_mt5_capabilities()
    assert capabilities.provider_id == MT5_PROVIDER_ID
    assert capabilities.supports_all(Capability.HISTORICAL_CANDLES, Capability.TICK_DATA)
    assert capabilities.supports_all(Capability.SYMBOL_SEARCH, Capability.TRADING_CALENDAR)
    assert "forex" in capabilities.supported_asset_classes
    assert "1m" in capabilities.supported_timeframes
    assert capabilities.metadata["source"] == "WO-011 static skeleton declaration"


def test_symbol_mapper_resolves_representative_mapping_only() -> None:
    mapper = MT5SymbolMapper()
    resolved = mapper.resolve(
        SymbolResolutionRequest(
            asset_id="EUR_USD",
            canonical_symbol="EUR/USD",
            asset_class="forex",
            provider_id="mt5",
        )
    )
    assert resolved.status == ResolutionStatus.RESOLVED
    assert resolved.provider_symbol == "EURUSD"

    unmapped = mapper.resolve(
        SymbolResolutionRequest(
            asset_id="AUD_NZD",
            canonical_symbol="AUD/NZD",
            asset_class="forex",
            provider_id="mt5",
        )
    )
    assert unmapped.status == ResolutionStatus.UNMAPPED
    assert unmapped.provider_symbol is None


def test_symbol_mapper_rejects_wrong_provider_scope() -> None:
    mapper = MT5SymbolMapper()
    result = mapper.resolve(
        SymbolResolutionRequest(
            asset_id="EUR_USD",
            canonical_symbol="EUR/USD",
            asset_class="forex",
            provider_id="dukascopy",
        )
    )
    assert result.status == ResolutionStatus.UNSUPPORTED


def test_timeframe_mapper_resolves_native_and_unsupported_cases() -> None:
    mapper = MT5TimeframeMapper()
    resolved = mapper.resolve(
        TimeframeResolutionRequest(
            provider_id="mt5",
            asset_id="EUR_USD",
            provider_symbol="EURUSD",
            canonical_timeframe="1m",
        )
    )
    assert resolved.status == ResolutionStatus.RESOLVED
    assert resolved.native_timeframe == "TIMEFRAME_M1"

    monthly = mapper.resolve(
        TimeframeResolutionRequest(
            provider_id="mt5",
            asset_id="EUR_USD",
            provider_symbol="EURUSD",
            canonical_timeframe="1mo",
        )
    )
    assert monthly.status == ResolutionStatus.RESOLVED
    assert monthly.native_timeframe == "TIMEFRAME_MN1"

    tick = mapper.resolve(
        TimeframeResolutionRequest(
            provider_id="mt5",
            asset_id="EUR_USD",
            provider_symbol="EURUSD",
            canonical_timeframe="tick",
        )
    )
    assert tick.status == ResolutionStatus.UNSUPPORTED

    unsupported = mapper.resolve(
        TimeframeResolutionRequest(
            provider_id="mt5",
            asset_id="EUR_USD",
            provider_symbol="EURUSD",
            canonical_timeframe="2m",
        )
    )
    assert unsupported.status == ResolutionStatus.UNSUPPORTED


def test_lifecycle_and_static_health_do_not_contact_terminal() -> None:
    provider = MT5Provider()
    context = ProviderRuntimeContext(
        run_id="run-1",
        contract_version=provider.contract_version,
        requested_at=datetime.now(UTC),
    )
    assert provider.initialized is False
    provider.initialize(context)
    assert provider.initialized is True
    health = provider.health_check()
    assert health.provider_id == "mt5"
    assert health.status == HealthStatus.DEGRADED
    assert health.details["external_communication"] is False
    assert health.details["terminal_check"] is False
    provider.shutdown(context)
    assert provider.initialized is False


def test_external_terminal_methods_raise_not_implemented() -> None:
    provider = MT5Provider()
    start = datetime(2026, 1, 1, tzinfo=UTC)
    time_range = DateTimeRange(start=start, end=start + timedelta(hours=1))
    history_request = HistoricalDownloadRequest(
        asset_id="EUR_USD",
        canonical_symbol="EUR/USD",
        provider_symbol="EURUSD",
        timeframe="1m",
        time_range=time_range,
        contract_version="market-data-contract-v1.0",
    )
    tick_request = TickDownloadRequest(
        asset_id="EUR_USD",
        canonical_symbol="EUR/USD",
        provider_symbol="EURUSD",
        time_range=time_range,
        contract_version="market-data-contract-v1.0",
    )
    with pytest.raises(NotImplementedError):
        provider.download_history(history_request)
    with pytest.raises(NotImplementedError):
        provider.download_ticks(tick_request)
    with pytest.raises(NotImplementedError):
        provider.fetch_metadata()


def test_metatrader5_package_is_not_imported_by_mt5_adapter() -> None:
    forbidden_tokens = {
        "import MetaTrader5",
        "from MetaTrader5",
        "MetaTrader5.",
        "mt5.initialize",
        "mt5.login",
        "mt5.shutdown",
        "copy_rates",
        "copy_ticks",
    }
    for path in Path("src/trading_system/providers/mt5").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for token in forbidden_tokens:
            assert token not in text, f"Forbidden token {token!r} found in {path}"


def test_no_forbidden_runtime_features_in_mt5_skeleton() -> None:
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
        "yfinance",
    }
    for path in Path("src/trading_system/providers/mt5").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for token in forbidden_tokens:
            assert token not in text, f"Forbidden token {token!r} found in {path}"
