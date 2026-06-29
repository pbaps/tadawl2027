"""Reusable provider conformance rules.

The rules in this module inspect provider contracts only. They do not call
provider download methods, do not perform network communication, and do not use
provider-specific branching.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import Any, Iterable, Mapping

from trading_system.providers.base import (
    BaseProvider,
    CapabilitySet,
    HealthCheckResult,
    HealthStatus,
    ProviderCapabilities,
    ProviderMetadata,
    ResolutionStatus,
    SymbolResolutionRequest,
    TimeframeResolutionRequest,
)

REQUIRED_PROVIDER_METHODS: frozenset[str] = frozenset(
    {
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
)

VALID_HEALTH_STATUSES: frozenset[HealthStatus] = frozenset(HealthStatus)
VALID_RESOLUTION_STATUSES: frozenset[ResolutionStatus] = frozenset(ResolutionStatus)


@dataclass(frozen=True, slots=True)
class ConformanceViolation:
    """Provider contract violation discovered by a conformance rule."""

    rule_id: str
    message: str
    details: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "details", MappingProxyType(dict(self.details)))


@dataclass(frozen=True, slots=True)
class ConformanceResult:
    """Immutable result of a provider conformance validation run."""

    provider_id: str
    passed: bool
    violations: tuple[ConformanceViolation, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "violations", tuple(self.violations))


def validate_interface_completeness(provider: object) -> tuple[ConformanceViolation, ...]:
    """Validate that a provider instance implements the required interface."""

    violations: list[ConformanceViolation] = []
    if not isinstance(provider, BaseProvider):
        violations.append(
            ConformanceViolation(
                "provider.interface.base_provider",
                "provider must inherit from BaseProvider",
                {"type": type(provider).__name__},
            )
        )
        return tuple(violations)

    missing = [method for method in sorted(REQUIRED_PROVIDER_METHODS) if not callable(getattr(provider, method, None))]
    if missing:
        violations.append(
            ConformanceViolation(
                "provider.interface.required_methods",
                "provider is missing required callable methods",
                {"missing": tuple(missing)},
            )
        )
    if not provider.provider_id:
        violations.append(
            ConformanceViolation("provider.interface.provider_id", "provider_id must be non-empty")
        )
    if not provider.contract_version:
        violations.append(
            ConformanceViolation("provider.interface.contract_version", "contract_version must be non-empty")
        )
    return tuple(violations)


def validate_capabilities_model(capabilities: Any) -> tuple[ConformanceViolation, ...]:
    """Validate immutable provider capability declarations."""

    violations: list[ConformanceViolation] = []
    if not isinstance(capabilities, ProviderCapabilities):
        return (
            ConformanceViolation(
                "provider.capabilities.type",
                "get_capabilities must return ProviderCapabilities",
                {"type": type(capabilities).__name__},
            ),
        )
    if not capabilities.provider_id:
        violations.append(ConformanceViolation("provider.capabilities.provider_id", "provider_id is required"))
    if not capabilities.contract_version:
        violations.append(
            ConformanceViolation("provider.capabilities.contract_version", "contract_version is required")
        )
    if not isinstance(capabilities.capabilities, CapabilitySet):
        violations.append(
            ConformanceViolation("provider.capabilities.capability_set", "capabilities must be a CapabilitySet")
        )
    if not capabilities.supported_asset_classes:
        violations.append(
            ConformanceViolation("provider.capabilities.asset_classes", "supported_asset_classes must not be empty")
        )
    if not capabilities.supported_timeframes:
        violations.append(
            ConformanceViolation("provider.capabilities.timeframes", "supported_timeframes must not be empty")
        )
    return tuple(violations)


def validate_provider_metadata(metadata: Any, *, provider_id: str, contract_version: str) -> tuple[ConformanceViolation, ...]:
    """Validate provider metadata returned by the contract."""

    violations: list[ConformanceViolation] = []
    if not isinstance(metadata, ProviderMetadata):
        return (
            ConformanceViolation(
                "provider.metadata.type",
                "fetch_metadata must return ProviderMetadata",
                {"type": type(metadata).__name__},
            ),
        )
    if metadata.provider_id != provider_id:
        violations.append(
            ConformanceViolation(
                "provider.metadata.provider_id",
                "metadata provider_id must match provider.provider_id",
                {"expected": provider_id, "actual": metadata.provider_id},
            )
        )
    if metadata.contract_version != contract_version:
        violations.append(
            ConformanceViolation(
                "provider.metadata.contract_version",
                "metadata contract_version must match provider.contract_version",
                {"expected": contract_version, "actual": metadata.contract_version},
            )
        )
    for field_name in ("provider_name", "provider_version", "timezone"):
        if not getattr(metadata, field_name):
            violations.append(
                ConformanceViolation(
                    f"provider.metadata.{field_name}",
                    f"metadata {field_name} must be non-empty",
                )
            )
    return tuple(violations)


def validate_health_model(health: Any, *, provider_id: str) -> tuple[ConformanceViolation, ...]:
    """Validate provider health check result shape and status."""

    if not isinstance(health, HealthCheckResult):
        return (
            ConformanceViolation(
                "provider.health.type",
                "health_check must return HealthCheckResult",
                {"type": type(health).__name__},
            ),
        )
    violations: list[ConformanceViolation] = []
    if health.provider_id != provider_id:
        violations.append(
            ConformanceViolation(
                "provider.health.provider_id",
                "health provider_id must match provider.provider_id",
                {"expected": provider_id, "actual": health.provider_id},
            )
        )
    if health.status not in VALID_HEALTH_STATUSES:
        violations.append(ConformanceViolation("provider.health.status", "health status is invalid"))
    return tuple(violations)


def validate_symbol_resolution(provider: BaseProvider, request: SymbolResolutionRequest) -> tuple[ConformanceViolation, ...]:
    """Validate symbol resolution behavior without provider runtime communication."""

    try:
        resolution = provider.resolve_symbol(request)
    except Exception as exc:  # noqa: BLE001 - conformance must report contract failures.
        return (
            ConformanceViolation(
                "provider.symbol_resolution.exception",
                "resolve_symbol must not raise for a contract request",
                {"exception": type(exc).__name__},
            ),
        )
    violations: list[ConformanceViolation] = []
    if resolution.provider_id != provider.provider_id:
        violations.append(
            ConformanceViolation("provider.symbol_resolution.provider_id", "provider_id mismatch")
        )
    if resolution.asset_id != request.asset_id:
        violations.append(ConformanceViolation("provider.symbol_resolution.asset_id", "asset_id mismatch"))
    if resolution.status not in VALID_RESOLUTION_STATUSES:
        violations.append(ConformanceViolation("provider.symbol_resolution.status", "invalid resolution status"))
    return tuple(violations)


def validate_timeframe_resolution(
    provider: BaseProvider, request: TimeframeResolutionRequest
) -> tuple[ConformanceViolation, ...]:
    """Validate timeframe resolution behavior without provider runtime communication."""

    try:
        resolution = provider.resolve_timeframe(request)
    except Exception as exc:  # noqa: BLE001 - conformance must report contract failures.
        return (
            ConformanceViolation(
                "provider.timeframe_resolution.exception",
                "resolve_timeframe must not raise for a contract request",
                {"exception": type(exc).__name__},
            ),
        )
    violations: list[ConformanceViolation] = []
    if resolution.provider_id != provider.provider_id:
        violations.append(
            ConformanceViolation("provider.timeframe_resolution.provider_id", "provider_id mismatch")
        )
    if resolution.canonical_timeframe != request.canonical_timeframe:
        violations.append(
            ConformanceViolation("provider.timeframe_resolution.timeframe", "canonical timeframe mismatch")
        )
    if resolution.status not in VALID_RESOLUTION_STATUSES:
        violations.append(ConformanceViolation("provider.timeframe_resolution.status", "invalid resolution status"))
    return tuple(violations)


def merge_violations(groups: Iterable[Iterable[ConformanceViolation]]) -> tuple[ConformanceViolation, ...]:
    """Return a flat immutable violation tuple."""

    return tuple(violation for group in groups for violation in group)
