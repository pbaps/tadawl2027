"""Reusable timeframe resolution types."""

from __future__ import annotations

from dataclasses import dataclass

from .types import ResolutionStatus


@dataclass(frozen=True, slots=True)
class TimeframeResolutionRequest:
    """Canonical timeframe resolution request."""

    provider_id: str
    asset_id: str
    provider_symbol: str
    canonical_timeframe: str


@dataclass(frozen=True, slots=True)
class TimeframeResolution:
    """Result of mapping a canonical timeframe to a provider-native timeframe."""

    provider_id: str
    canonical_timeframe: str
    status: ResolutionStatus
    native_timeframe: str | None = None
    requires_aggregation: bool = False
    reason: str | None = None

    def __post_init__(self) -> None:
        if self.status == ResolutionStatus.RESOLVED and not self.native_timeframe:
            raise ValueError("resolved timeframe mappings require native_timeframe")
        if self.status == ResolutionStatus.REQUIRES_AGGREGATION and not self.requires_aggregation:
            raise ValueError("requires_aggregation status must set requires_aggregation=True")
