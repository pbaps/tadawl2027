"""Dukascopy adapter skeleton tests for WO-010."""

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
from trading_system.providers.base.exceptions import ProviderUnavailableError
from trading_system.providers.dukascopy import DUKASCOPY_PROVIDER_ID, DukascopyProvider
from trading_system.providers.dukascopy.capabilities import get_dukascopy_capabilities
from trading_system.providers.dukascopy.symbol_mapper import DukascopySymbolMapper
from trading_system.providers.dukascopy.timeframe_mapper import DukascopyTimeframeMapper


def test_dukascopy_provider_inherits_base_provider_and_is_concrete() -> None:
    assert issubclass(DukascopyProvider, BaseProvider)
    assert not inspect.isabstract(DukascopyProvider)
    provider = DukascopyProvider()
    assert isinstance(provider, BaseProvider)
    assert provider.provider_id == "dukascopy"


def test_dukascopy_provider_resolves_complete_interface() -> None:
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
    provider = DukascopyProvider()
    for method_name in expected_methods:
        assert callable(getattr(provider, method_name))


def test_dukascopy_capability_declaration_is_static_and_provider_scoped() -> None:
    capabilities = get_dukascopy_capabilities()
    assert capabilities.provider_id == DUKASCOPY_PROVIDER_ID
    assert capabilities.supports_all(Capability.HISTORICAL_CANDLES, Capability.TICK_DATA)
    assert Capability.LIVE_STREAMING not in capabilities.capabilities.supported
    assert "forex" in capabilities.supported_asset_classes
    assert "1m" in capabilities.supported_timeframes
    assert capabilities.metadata["source"] == "WO-010 static skeleton declaration"


def test_symbol_mapper_resolves_representative_mapping_only() -> None:
    mapper = DukascopySymbolMapper()
    resolved = mapper.resolve(
        SymbolResolutionRequest(
            asset_id="EUR_USD",
            canonical_symbol="EUR/USD",
            asset_class="forex",
            provider_id="dukascopy",
        )
    )
    assert resolved.status == ResolutionStatus.RESOLVED
    assert resolved.provider_symbol == "EURUSD"

    unmapped = mapper.resolve(
        SymbolResolutionRequest(
            asset_id="AUD_NZD",
            canonical_symbol="AUD/NZD",
            asset_class="forex",
            provider_id="dukascopy",
        )
    )
    assert unmapped.status == ResolutionStatus.UNMAPPED
    assert unmapped.provider_symbol is None


def test_symbol_mapper_rejects_wrong_provider_scope() -> None:
    mapper = DukascopySymbolMapper()
    result = mapper.resolve(
        SymbolResolutionRequest(
            asset_id="EUR_USD",
            canonical_symbol="EUR/USD",
            asset_class="forex",
            provider_id="mt5",
        )
    )
    assert result.status == ResolutionStatus.UNSUPPORTED


def test_timeframe_mapper_resolves_native_and_aggregation_cases() -> None:
    mapper = DukascopyTimeframeMapper()
    resolved = mapper.resolve(
        TimeframeResolutionRequest(
            provider_id="dukascopy",
            asset_id="EUR_USD",
            provider_symbol="EURUSD",
            canonical_timeframe="1m",
        )
    )
    assert resolved.status == ResolutionStatus.RESOLVED
    assert resolved.native_timeframe == "M1"

    weekly = mapper.resolve(
        TimeframeResolutionRequest(
            provider_id="dukascopy",
            asset_id="EUR_USD",
            provider_symbol="EURUSD",
            canonical_timeframe="1w",
        )
    )
    assert weekly.status == ResolutionStatus.REQUIRES_AGGREGATION
    assert weekly.requires_aggregation is True

    unsupported = mapper.resolve(
        TimeframeResolutionRequest(
            provider_id="dukascopy",
            asset_id="EUR_USD",
            provider_symbol="EURUSD",
            canonical_timeframe="2m",
        )
    )
    assert unsupported.status == ResolutionStatus.UNSUPPORTED


def test_lifecycle_and_static_health_do_not_contact_provider() -> None:
    provider = DukascopyProvider()
    context = ProviderRuntimeContext(
        run_id="run-1",
        contract_version=provider.contract_version,
        requested_at=datetime.now(UTC),
    )
    assert provider.initialized is False
    provider.initialize(context)
    assert provider.initialized is True
    health = provider.health_check()
    assert health.provider_id == "dukascopy"
    assert health.status == HealthStatus.DEGRADED
    assert health.details["external_communication"] is False
    provider.shutdown(context)
    assert provider.initialized is False


def test_history_requires_injected_transport_and_other_external_methods_remain_unimplemented() -> None:
    provider = DukascopyProvider()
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
    with pytest.raises(ProviderUnavailableError):
        provider.download_history(history_request)
    with pytest.raises(NotImplementedError):
        provider.download_ticks(tick_request)
    with pytest.raises(NotImplementedError):
        provider.fetch_metadata()


def test_no_http_libraries_imported_by_dukascopy_adapter() -> None:
    forbidden_tokens = {
        "import requests",
        "from requests",
        "import httpx",
        "from httpx",
        "import aiohttp",
        "from aiohttp",
        "urllib.request",
        "socket",
    }
    for path in Path("src/trading_system/providers/dukascopy").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for token in forbidden_tokens:
            assert token not in text, f"Forbidden token {token!r} found in {path}"


def test_no_forbidden_runtime_features_in_dukascopy_skeleton() -> None:
    forbidden_tokens = {
        "pandas.read_csv",
        "pyarrow",
        "parquet",
        "sqlalchemy.create_engine",
        "psycopg",
        "COPY ",
        "UPSERT",
        "MetaTrader5",
        "yfinance",
    }
    for path in Path("src/trading_system/providers/dukascopy").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for token in forbidden_tokens:
            assert token not in text, f"Forbidden token {token!r} found in {path}"
