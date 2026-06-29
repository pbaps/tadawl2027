"""Provider contract conformance validation framework.

The validator is provider-independent and performs contract-level checks only.
It does not call download methods, does not execute concrete provider runtimes,
and does not perform network, filesystem, parsing, database, or trading work.
"""

from __future__ import annotations

from dataclasses import dataclass

from trading_system.providers.base import BaseProvider, SymbolResolutionRequest, TimeframeResolutionRequest

from .conformance_rules import (
    ConformanceResult,
    ConformanceViolation,
    merge_violations,
    validate_capabilities_model,
    validate_health_model,
    validate_interface_completeness,
    validate_provider_metadata,
    validate_symbol_resolution,
    validate_timeframe_resolution,
)


@dataclass(frozen=True, slots=True)
class ProviderConformanceValidator:
    """Reusable conformance validator for BaseProvider implementations."""

    symbol_request: SymbolResolutionRequest
    timeframe_request: TimeframeResolutionRequest

    def validate(self, provider: object) -> ConformanceResult:
        """Validate provider contract conformance without provider execution."""

        provider_id = getattr(provider, "provider_id", type(provider).__name__)
        interface_violations = validate_interface_completeness(provider)
        if interface_violations or not isinstance(provider, BaseProvider):
            return ConformanceResult(
                provider_id=str(provider_id),
                passed=False,
                violations=interface_violations,
            )

        violations: list[ConformanceViolation] = []
        try:
            capabilities = provider.get_capabilities()
        except Exception as exc:  # noqa: BLE001 - conformance reports provider contract failures.
            violations.append(
                ConformanceViolation(
                    "provider.capabilities.exception",
                    "get_capabilities must not raise during conformance validation",
                    {"exception": type(exc).__name__},
                )
            )
            capabilities = None

        try:
            health = provider.health_check()
        except Exception as exc:  # noqa: BLE001
            violations.append(
                ConformanceViolation(
                    "provider.health.exception",
                    "health_check must not raise during conformance validation",
                    {"exception": type(exc).__name__},
                )
            )
            health = None

        try:
            metadata = provider.fetch_metadata()
        except NotImplementedError:
            violations.append(
                ConformanceViolation(
                    "provider.metadata.not_implemented",
                    "fetch_metadata must return metadata for conformance validation",
                )
            )
            metadata = None
        except Exception as exc:  # noqa: BLE001
            violations.append(
                ConformanceViolation(
                    "provider.metadata.exception",
                    "fetch_metadata must not raise during conformance validation",
                    {"exception": type(exc).__name__},
                )
            )
            metadata = None

        groups = [
            violations,
            validate_capabilities_model(capabilities),
            validate_health_model(health, provider_id=provider.provider_id),
            validate_provider_metadata(
                metadata,
                provider_id=provider.provider_id,
                contract_version=provider.contract_version,
            ),
            validate_symbol_resolution(provider, self.symbol_request),
            validate_timeframe_resolution(provider, self.timeframe_request),
        ]
        all_violations = merge_violations(groups)
        return ConformanceResult(
            provider_id=provider.provider_id,
            passed=not all_violations,
            violations=all_violations,
        )
