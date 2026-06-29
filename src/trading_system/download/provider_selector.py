"""Provider selection for historical download orchestration.

Selection is based only on registered provider objects, their static capability
metadata, and an explicit priority policy. The selector does not probe providers
or call any method that performs external communication.
"""

from __future__ import annotations

from dataclasses import dataclass
from types import MappingProxyType
from typing import Mapping, Sequence

from trading_system.download.job import HistoricalDownloadJob
from trading_system.providers.base import BaseProvider, Capability, ResolutionStatus, SymbolResolutionRequest, TimeframeResolutionRequest


class NoProviderAvailable(ValueError):
    """Raised when no registered provider can satisfy a job."""


@dataclass(frozen=True, slots=True)
class ProviderRejection:
    """Reason a provider was rejected during selection."""

    provider_id: str
    reason: str


@dataclass(frozen=True, slots=True)
class ProviderSelection:
    """Result of provider selection for one job."""

    job_id: str
    provider_id: str
    provider_symbol: str
    native_timeframe: str | None
    requires_aggregation: bool
    rejections: tuple[ProviderRejection, ...] = ()


class StaticProviderSelector:
    """Select providers by static capabilities and priority only."""

    AUTO_PROVIDER = "auto"

    def __init__(self, providers: Mapping[str, BaseProvider], priority_policy: Sequence[str]) -> None:
        if not providers:
            raise ValueError("at least one provider is required")
        if not priority_policy:
            raise ValueError("provider priority policy is required")
        missing = [provider_id for provider_id in priority_policy if provider_id not in providers]
        if missing:
            raise ValueError(f"priority policy references unknown providers: {', '.join(missing)}")
        self._providers = MappingProxyType(dict(providers))
        self._priority_policy = tuple(priority_policy)

    @property
    def providers(self) -> Mapping[str, BaseProvider]:
        """Return registered provider objects."""

        return self._providers

    @property
    def priority_policy(self) -> tuple[str, ...]:
        """Return provider priority order."""

        return self._priority_policy

    def select(self, job: HistoricalDownloadJob) -> ProviderSelection:
        """Return the first provider that statically satisfies the job."""

        candidates = self._candidate_provider_ids(job)
        rejections: list[ProviderRejection] = []
        for provider_id in candidates:
            provider = self._providers.get(provider_id)
            if provider is None:
                rejections.append(ProviderRejection(provider_id=provider_id, reason="provider is not registered"))
                continue
            rejection = self._validate_provider(job, provider)
            if rejection is not None:
                rejections.append(rejection)
                continue
            symbol = provider.resolve_symbol(
                SymbolResolutionRequest(
                    asset_id=job.asset,
                    canonical_symbol=self._canonical_symbol(job),
                    asset_class=self._asset_class(job),
                    provider_id=provider.provider_id,
                )
            )
            if symbol.status is not ResolutionStatus.RESOLVED or symbol.provider_symbol is None:
                rejections.append(
                    ProviderRejection(
                        provider_id=provider.provider_id,
                        reason=f"symbol resolution failed: {symbol.status.value}",
                    )
                )
                continue
            timeframe = provider.resolve_timeframe(
                TimeframeResolutionRequest(
                    provider_id=provider.provider_id,
                    asset_id=job.asset,
                    provider_symbol=symbol.provider_symbol,
                    canonical_timeframe=job.timeframe,
                )
            )
            if timeframe.status not in {ResolutionStatus.RESOLVED, ResolutionStatus.REQUIRES_AGGREGATION}:
                rejections.append(
                    ProviderRejection(
                        provider_id=provider.provider_id,
                        reason=f"timeframe resolution failed: {timeframe.status.value}",
                    )
                )
                continue
            return ProviderSelection(
                job_id=job.job_id,
                provider_id=provider.provider_id,
                provider_symbol=symbol.provider_symbol,
                native_timeframe=timeframe.native_timeframe,
                requires_aggregation=timeframe.requires_aggregation,
                rejections=tuple(rejections),
            )
        raise NoProviderAvailable("no provider satisfies the job")

    def _candidate_provider_ids(self, job: HistoricalDownloadJob) -> tuple[str, ...]:
        requested = job.provider.strip().lower()
        if requested and requested != self.AUTO_PROVIDER:
            return (requested,)
        return self._priority_policy

    def _validate_provider(self, job: HistoricalDownloadJob, provider: BaseProvider) -> ProviderRejection | None:
        capabilities = provider.get_capabilities()
        if not capabilities.supports_all(Capability.HISTORICAL_CANDLES):
            return ProviderRejection(provider_id=provider.provider_id, reason="historical candles are not declared")
        asset_class = self._asset_class(job)
        if asset_class and asset_class not in capabilities.supported_asset_classes:
            return ProviderRejection(provider_id=provider.provider_id, reason=f"asset class unsupported: {asset_class}")
        if job.timeframe not in capabilities.supported_timeframes:
            return ProviderRejection(provider_id=provider.provider_id, reason=f"timeframe unsupported: {job.timeframe}")
        if capabilities.metadata.get("availability") == "unavailable":
            return ProviderRejection(provider_id=provider.provider_id, reason="provider is declared unavailable")
        return None

    @staticmethod
    def _asset_class(job: HistoricalDownloadJob) -> str:
        value = job.metadata.get("asset_class") if job.metadata else None
        return str(value or "").strip()

    @staticmethod
    def _canonical_symbol(job: HistoricalDownloadJob) -> str:
        value = job.metadata.get("canonical_symbol") if job.metadata else None
        return str(value or job.asset).strip()
