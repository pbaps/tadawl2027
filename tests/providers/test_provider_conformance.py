"""Provider contract conformance tests for WO-019."""

from __future__ import annotations

import importlib
import inspect
from datetime import UTC, datetime
from typing import Any, Mapping

from trading_system.providers.base import (
    BaseProvider,
    Capability,
    CapabilitySet,
    HealthCheckResult,
    HealthStatus,
    HistoricalDownloadRequest,
    ProviderArtifact,
    ProviderCapabilities,
    ProviderMetadata,
    ProviderRuntimeContext,
    ResolutionStatus,
    SymbolResolution,
    SymbolResolutionRequest,
    TickDownloadRequest,
    TimeframeResolution,
    TimeframeResolutionRequest,
)
from trading_system.providers.conformance import ProviderConformanceValidator
from trading_system.providers.conformance_rules import (
    ConformanceResult,
    REQUIRED_PROVIDER_METHODS,
    validate_capabilities_model,
    validate_health_model,
    validate_interface_completeness,
    validate_provider_metadata,
)


class CompliantFakeProvider(BaseProvider):
    """Fake provider used only for conformance validation tests."""

    def __init__(self) -> None:
        super().__init__(provider_id="fake", contract_version="provider-interface-contract/v1")

    def initialize(self, context: ProviderRuntimeContext) -> None:
        return None

    def shutdown(self, context: ProviderRuntimeContext) -> None:
        return None

    def health_check(self, scope: Mapping[str, Any] | None = None) -> HealthCheckResult:
        return HealthCheckResult(
            provider_id=self.provider_id,
            status=HealthStatus.HEALTHY,
            checked_at=datetime.now(UTC),
        )

    def get_capabilities(self, scope: Mapping[str, Any] | None = None) -> ProviderCapabilities:
        return ProviderCapabilities(
            provider_id=self.provider_id,
            contract_version=self.contract_version,
            capabilities=CapabilitySet(
                frozenset({Capability.HISTORICAL_CANDLES, Capability.MINUTE_HISTORY})
            ),
            supported_asset_classes=frozenset({"forex"}),
            supported_timeframes=frozenset({"1m"}),
            limitations=("fake provider for tests only",),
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
        raise NotImplementedError("fake provider does not download")

    def download_ticks(self, request: TickDownloadRequest) -> ProviderArtifact:
        raise NotImplementedError("fake provider does not download")

    def fetch_metadata(self, scope: Mapping[str, Any] | None = None) -> ProviderMetadata:
        return ProviderMetadata(
            provider_id=self.provider_id,
            provider_name="Fake Provider",
            provider_version="0.0.0-test",
            contract_version=self.contract_version,
            timezone="UTC",
            supported_assets=("EUR_USD",),
            supported_timeframes=("1m",),
            known_limitations=("test double",),
        )


class InvalidCapabilitiesFakeProvider(CompliantFakeProvider):
    def get_capabilities(self, scope: Mapping[str, Any] | None = None) -> ProviderCapabilities:
        return ProviderCapabilities(
            provider_id=self.provider_id,
            contract_version=self.contract_version,
            capabilities=CapabilitySet(frozenset()),
            supported_asset_classes=frozenset(),
            supported_timeframes=frozenset(),
        )


class InvalidMetadataFakeProvider(CompliantFakeProvider):
    def fetch_metadata(self, scope: Mapping[str, Any] | None = None) -> ProviderMetadata:
        return ProviderMetadata(
            provider_id="different",
            provider_name="",
            provider_version="0.0.0-test",
            contract_version="different-contract",
            timezone="UTC",
        )


class InvalidHealthFakeProvider(CompliantFakeProvider):
    def health_check(self, scope: Mapping[str, Any] | None = None) -> object:
        return {"status": "healthy"}


class MissingMetadataFakeProvider(CompliantFakeProvider):
    def fetch_metadata(self, scope: Mapping[str, Any] | None = None) -> ProviderMetadata:
        raise NotImplementedError("metadata not implemented")


def make_validator() -> ProviderConformanceValidator:
    return ProviderConformanceValidator(
        symbol_request=SymbolResolutionRequest(
            asset_id="EUR_USD",
            canonical_symbol="EUR/USD",
            asset_class="forex",
            provider_id="fake",
        ),
        timeframe_request=TimeframeResolutionRequest(
            provider_id="fake",
            asset_id="EUR_USD",
            provider_symbol="EURUSD",
            canonical_timeframe="1m",
        ),
    )


def test_compliant_provider_passes_conformance() -> None:
    result = make_validator().validate(CompliantFakeProvider())
    assert isinstance(result, ConformanceResult)
    assert result.passed is True
    assert result.violations == ()


def test_non_provider_fails_interface_validation() -> None:
    result = make_validator().validate(object())
    assert result.passed is False
    assert {violation.rule_id for violation in result.violations} == {"provider.interface.base_provider"}


def test_required_method_rule_matches_provider_contract() -> None:
    assert REQUIRED_PROVIDER_METHODS == set(BaseProvider.__abstractmethods__)
    assert inspect.isabstract(BaseProvider)


def test_invalid_capability_declarations_fail() -> None:
    result = make_validator().validate(InvalidCapabilitiesFakeProvider())
    rule_ids = {violation.rule_id for violation in result.violations}
    assert result.passed is False
    assert "provider.capabilities.asset_classes" in rule_ids
    assert "provider.capabilities.timeframes" in rule_ids


def test_missing_interface_methods_fail_for_non_provider_object() -> None:
    violations = validate_interface_completeness(object())
    assert violations
    assert violations[0].rule_id == "provider.interface.base_provider"


def test_invalid_metadata_fails() -> None:
    result = make_validator().validate(InvalidMetadataFakeProvider())
    rule_ids = {violation.rule_id for violation in result.violations}
    assert result.passed is False
    assert "provider.metadata.provider_id" in rule_ids
    assert "provider.metadata.contract_version" in rule_ids
    assert "provider.metadata.provider_name" in rule_ids


def test_missing_metadata_fails_without_provider_runtime() -> None:
    result = make_validator().validate(MissingMetadataFakeProvider())
    assert result.passed is False
    assert "provider.metadata.not_implemented" in {violation.rule_id for violation in result.violations}


def test_invalid_health_model_fails() -> None:
    result = make_validator().validate(InvalidHealthFakeProvider())
    assert result.passed is False
    assert "provider.health.type" in {violation.rule_id for violation in result.violations}


def test_rule_functions_reject_wrong_return_types() -> None:
    assert validate_capabilities_model({})[0].rule_id == "provider.capabilities.type"
    assert validate_health_model({}, provider_id="fake")[0].rule_id == "provider.health.type"
    assert (
        validate_provider_metadata({}, provider_id="fake", contract_version="v1")[0].rule_id
        == "provider.metadata.type"
    )


def test_conformance_does_not_call_download_methods() -> None:
    provider = CompliantFakeProvider()
    result = make_validator().validate(provider)
    assert result.passed is True


def test_no_forbidden_runtime_imports_or_io_in_conformance_modules() -> None:
    modules = [
        importlib.import_module("trading_system.providers.conformance"),
        importlib.import_module("trading_system.providers.conformance_rules"),
    ]
    forbidden_tokens = {
        "requests",
        "httpx",
        "aiohttp",
        "urllib",
        "MetaTrader5",
        "yfinance",
        "yahooquery",
        "psycopg",
        "sqlalchemy.create_engine",
        "open(",
        "Path(",
        "threading",
        "multiprocessing",
        "subprocess",
    }
    for module in modules:
        source = inspect.getsource(module)
        for token in forbidden_tokens:
            assert token not in source
