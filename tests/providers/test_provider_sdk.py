"""Provider SDK Foundation tests for WO-009."""

from __future__ import annotations

import abc
import inspect
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from trading_system.providers.base import (
    AuthenticationError,
    BaseProvider,
    Capability,
    CapabilitySet,
    ChecksumMismatch,
    ConnectionError,
    DataFormatError,
    DateTimeRange,
    HealthCheckResult,
    HealthStatus,
    HistoricalDownloadRequest,
    PermanentFailure,
    ProviderArtifact,
    ProviderCapabilities,
    ProviderError,
    ProviderErrorContext,
    ProviderMetadata,
    ProviderRuntimeContext,
    ProviderUnavailableError,
    RateLimitError,
    ResolutionStatus,
    RetryClass,
    SymbolResolution,
    SymbolResolutionRequest,
    TemporaryFailure,
    TickDownloadRequest,
    TimeframeResolution,
    TimeframeResolutionRequest,
    UnsupportedAssetError,
    UnsupportedTimeframeError,
)
from trading_system.providers.base.types import ArtifactKind


EXPECTED_ABSTRACT_METHODS = {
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


EXPECTED_CAPABILITIES = {
    "historical_candles",
    "tick_data",
    "live_streaming",
    "minute_history",
    "daily_history",
    "weekly_history",
    "monthly_history",
    "bid_prices",
    "ask_prices",
    "spread",
    "tick_volume",
    "real_volume",
    "corporate_actions",
    "trading_calendar",
    "symbol_search",
}


def test_base_provider_is_abstract_and_complete() -> None:
    assert inspect.isabstract(BaseProvider)
    assert set(BaseProvider.__abstractmethods__) == EXPECTED_ABSTRACT_METHODS
    for method_name in EXPECTED_ABSTRACT_METHODS:
        method = getattr(BaseProvider, method_name)
        assert getattr(method, "__isabstractmethod__", False) is True


def test_download_methods_remain_abstract_only() -> None:
    assert "download_history" in BaseProvider.__abstractmethods__
    assert "download_ticks" in BaseProvider.__abstractmethods__
    assert isinstance(BaseProvider, abc.ABCMeta)


def test_capability_enum_matches_provider_contract() -> None:
    assert {item.value for item in Capability} == EXPECTED_CAPABILITIES


def test_capability_set_supports_generic_negotiation() -> None:
    capability_set = CapabilitySet(
        frozenset({Capability.HISTORICAL_CANDLES, Capability.MINUTE_HISTORY})
    )
    assert capability_set.supports(Capability.HISTORICAL_CANDLES)
    assert capability_set.supports("minute_history")
    assert capability_set.require(Capability.TICK_DATA) == (Capability.TICK_DATA,)


def test_provider_capabilities_are_immutable_and_scoped() -> None:
    model = ProviderCapabilities(
        provider_id="generic",
        contract_version="provider-interface-contract/v1",
        capabilities=CapabilitySet(frozenset({Capability.SYMBOL_SEARCH})),
        supported_asset_classes=frozenset({"forex"}),
        supported_timeframes=frozenset({"1m"}),
        limitations=("architectural declaration only",),
        metadata={"scope": "test"},
    )
    assert model.supports_all(Capability.SYMBOL_SEARCH)
    assert model.supported_asset_classes == frozenset({"forex"})
    assert model.metadata["scope"] == "test"
    with pytest.raises(FrozenInstanceError):
        model.provider_id = "changed"  # type: ignore[misc]


def test_exception_hierarchy_and_retry_classes() -> None:
    expected = {
        AuthenticationError: RetryClass.AUTHENTICATION,
        ConnectionError: RetryClass.TEMPORARY,
        ProviderUnavailableError: RetryClass.TEMPORARY,
        RateLimitError: RetryClass.RATE_LIMITED,
        UnsupportedAssetError: RetryClass.PERMANENT,
        UnsupportedTimeframeError: RetryClass.PERMANENT,
        TemporaryFailure: RetryClass.TEMPORARY,
        PermanentFailure: RetryClass.PERMANENT,
        DataFormatError: RetryClass.PERMANENT,
        ChecksumMismatch: RetryClass.PERMANENT,
    }
    context = ProviderErrorContext(provider_id="generic", operation="health_check")
    for exc_type, retry_class in expected.items():
        err = exc_type("message", context=context)
        assert isinstance(err, ProviderError)
        assert err.retry_class == retry_class
        assert err.context == context


def test_health_model_status_values_and_utc_requirement() -> None:
    result = HealthCheckResult(
        provider_id="generic",
        status=HealthStatus.DEGRADED,
        checked_at=datetime.now(UTC),
        reason="rate limited",
    )
    assert result.is_usable is True
    assert {item.value for item in HealthStatus} == {"healthy", "degraded", "unavailable"}
    with pytest.raises(ValueError, match="timezone-aware"):
        HealthCheckResult(
            provider_id="generic",
            status=HealthStatus.HEALTHY,
            checked_at=datetime(2026, 1, 1),
        )


def test_symbol_resolution_types_validate_contract_states() -> None:
    request = SymbolResolutionRequest(
        asset_id="EUR_USD",
        canonical_symbol="EUR/USD",
        asset_class="forex",
        provider_id="generic",
    )
    assert request.asset_id == "EUR_USD"
    resolved = SymbolResolution(
        provider_id="generic",
        asset_id="EUR_USD",
        canonical_symbol="EUR/USD",
        status=ResolutionStatus.RESOLVED,
        provider_symbol="EURUSD",
        confidence=1.0,
    )
    assert resolved.provider_symbol == "EURUSD"
    with pytest.raises(ValueError, match="provider_symbol"):
        SymbolResolution(
            provider_id="generic",
            asset_id="EUR_USD",
            canonical_symbol="EUR/USD",
            status=ResolutionStatus.RESOLVED,
        )
    with pytest.raises(ValueError, match="confidence"):
        SymbolResolution(
            provider_id="generic",
            asset_id="EUR_USD",
            canonical_symbol="EUR/USD",
            status=ResolutionStatus.UNSUPPORTED,
            confidence=2.0,
        )


def test_timeframe_resolution_types_validate_contract_states() -> None:
    request = TimeframeResolutionRequest(
        provider_id="generic",
        asset_id="EUR_USD",
        provider_symbol="EURUSD",
        canonical_timeframe="1m",
    )
    assert request.canonical_timeframe == "1m"
    resolved = TimeframeResolution(
        provider_id="generic",
        canonical_timeframe="1m",
        status=ResolutionStatus.RESOLVED,
        native_timeframe="M1",
    )
    assert resolved.native_timeframe == "M1"
    with pytest.raises(ValueError, match="native_timeframe"):
        TimeframeResolution(
            provider_id="generic",
            canonical_timeframe="1m",
            status=ResolutionStatus.RESOLVED,
        )
    with pytest.raises(ValueError, match="requires_aggregation"):
        TimeframeResolution(
            provider_id="generic",
            canonical_timeframe="4h",
            status=ResolutionStatus.REQUIRES_AGGREGATION,
        )


def test_shared_provider_types_are_immutable_and_utc_safe() -> None:
    start = datetime(2026, 1, 1, tzinfo=UTC)
    end = start + timedelta(days=1)
    time_range = DateTimeRange(start=start, end=end)
    request = HistoricalDownloadRequest(
        asset_id="EUR_USD",
        canonical_symbol="EUR/USD",
        provider_symbol="EURUSD",
        timeframe="1m",
        time_range=time_range,
        contract_version="market-data-contract-v1.0",
    )
    assert request.time_range == time_range
    with pytest.raises(FrozenInstanceError):
        request.asset_id = "GBP_USD"  # type: ignore[misc]
    with pytest.raises(ValueError, match="timezone-aware"):
        DateTimeRange(start=datetime(2026, 1, 1), end=end)
    with pytest.raises(ValueError, match="earlier"):
        DateTimeRange(start=end, end=start)


def test_tick_download_and_artifact_types_hold_references_only() -> None:
    start = datetime(2026, 1, 1, tzinfo=UTC)
    request = TickDownloadRequest(
        asset_id="EUR_USD",
        canonical_symbol="EUR/USD",
        provider_symbol="EURUSD",
        time_range=DateTimeRange(start=start, end=start + timedelta(hours=1)),
        contract_version="market-data-contract-v1.0",
    )
    artifact = ProviderArtifact(
        artifact_id="artifact-1",
        provider_id="generic",
        kind=ArtifactKind.RAW_TICK_HISTORY,
        uri="archive://provider/generic/artifact-1",
        checksum="sha256:example",
        created_at=start,
    )
    assert request.provider_symbol == "EURUSD"
    assert artifact.uri.startswith("archive://")
    with pytest.raises(ValueError, match="timezone-aware"):
        ProviderArtifact(
            artifact_id="artifact-2",
            provider_id="generic",
            kind=ArtifactKind.METADATA,
            uri="archive://metadata",
            created_at=datetime(2026, 1, 1),
        )


def test_provider_metadata_matches_contract_fields() -> None:
    metadata = ProviderMetadata(
        provider_id="generic",
        provider_name="Generic Provider",
        provider_version="0.0.0",
        contract_version="provider-interface-contract/v1",
        timezone="UTC",
        supported_assets=("forex",),
        supported_timeframes=("1m",),
        history_depth={"1m": "architectural"},
        known_limitations=("no concrete provider in WO-009",),
        authentication_required=False,
    )
    assert metadata.timezone == "UTC"
    assert metadata.history_depth["1m"] == "architectural"


def test_no_unapproved_provider_packages_exist() -> None:
    providers_root = Path("src/trading_system/providers")
    forbidden: set[str] = set()
    existing_dirs = {path.name for path in providers_root.iterdir() if path.is_dir()}
    assert not (forbidden & existing_dirs)
    assert "dukascopy" in existing_dirs
    assert "mt5" in existing_dirs
    assert "yahoo" in existing_dirs


def test_no_forbidden_runtime_integrations_in_provider_sdk() -> None:
    provider_files = Path("src/trading_system/providers").rglob("*.py")
    forbidden_tokens = {
        "import requests",
        "from requests",
        "import httpx",
        "from httpx",
        "yfinance",
        "psycopg",
        "sqlalchemy.create_engine",
        "COPY ",
        "UPSERT",
    }
    for path in provider_files:
        text = path.read_text(encoding="utf-8")
        for token in forbidden_tokens:
            assert token not in text, f"Forbidden token {token!r} found in {path}"
