"""Yahoo Finance timeframe mapping skeleton.

This module defines mapping infrastructure only. It contains no remote calls,
no download logic, no aggregation implementation, and no provider communication.
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Mapping

from trading_system.providers.base import ResolutionStatus, TimeframeResolution, TimeframeResolutionRequest

from .capabilities import YAHOO_PROVIDER_ID

REPRESENTATIVE_TIMEFRAME_MAPPINGS: Mapping[str, str] = MappingProxyType(
    {
        "1m": "1m",
        "5m": "5m",
        "15m": "15m",
        "1h": "1h",
        "1d": "1d",
        "1w": "1wk",
        "1mo": "1mo",
    }
)
UNSUPPORTED_SKELETON_TIMEFRAMES = frozenset({"tick"})


class YahooTimeframeMapper:
    """Static timeframe mapper for representative Yahoo Finance examples."""

    provider_id = YAHOO_PROVIDER_ID

    def __init__(self, mappings: Mapping[str, str] | None = None) -> None:
        self._mappings = MappingProxyType(dict(mappings or REPRESENTATIVE_TIMEFRAME_MAPPINGS))

    @property
    def mappings(self) -> Mapping[str, str]:
        """Return immutable timeframe mapping definitions."""

        return self._mappings

    def resolve(self, request: TimeframeResolutionRequest) -> TimeframeResolution:
        """Resolve canonical timeframe using static mapping definitions only."""

        if request.provider_id != self.provider_id:
            return TimeframeResolution(
                provider_id=self.provider_id,
                canonical_timeframe=request.canonical_timeframe,
                status=ResolutionStatus.UNSUPPORTED,
                reason="request provider_id does not match yahoo",
            )
        native = self._mappings.get(request.canonical_timeframe)
        if native is not None:
            return TimeframeResolution(
                provider_id=self.provider_id,
                canonical_timeframe=request.canonical_timeframe,
                status=ResolutionStatus.RESOLVED,
                native_timeframe=native,
                reason="representative static skeleton mapping",
            )
        if request.canonical_timeframe in UNSUPPORTED_SKELETON_TIMEFRAMES:
            return TimeframeResolution(
                provider_id=self.provider_id,
                canonical_timeframe=request.canonical_timeframe,
                status=ResolutionStatus.UNSUPPORTED,
                reason="tick requests are not declared for the Yahoo Finance skeleton",
            )
        return TimeframeResolution(
            provider_id=self.provider_id,
            canonical_timeframe=request.canonical_timeframe,
            status=ResolutionStatus.UNSUPPORTED,
            reason="no Yahoo Finance timeframe mapping defined in skeleton",
        )
