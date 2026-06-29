"""Dukascopy timeframe mapping skeleton.

This module defines mapping infrastructure only. It contains no download logic,
no aggregation, and no provider communication.
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Mapping

from trading_system.providers.base import ResolutionStatus, TimeframeResolution, TimeframeResolutionRequest

from .capabilities import DUKASCOPY_PROVIDER_ID

REPRESENTATIVE_TIMEFRAME_MAPPINGS: Mapping[str, str] = MappingProxyType(
    {
        "tick": "tick",
        "1m": "M1",
        "5m": "M5",
        "15m": "M15",
        "1h": "H1",
        "4h": "H4",
        "1d": "D1",
    }
)
DERIVED_TIMEFRAMES_REQUIRING_AGGREGATION = frozenset({"1w", "1mo"})


class DukascopyTimeframeMapper:
    """Static timeframe mapper for representative Dukascopy examples."""

    provider_id = DUKASCOPY_PROVIDER_ID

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
                reason="request provider_id does not match dukascopy",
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
        if request.canonical_timeframe in DERIVED_TIMEFRAMES_REQUIRING_AGGREGATION:
            return TimeframeResolution(
                provider_id=self.provider_id,
                canonical_timeframe=request.canonical_timeframe,
                status=ResolutionStatus.REQUIRES_AGGREGATION,
                requires_aggregation=True,
                reason="weekly/monthly timeframes require future aggregation policy",
            )
        return TimeframeResolution(
            provider_id=self.provider_id,
            canonical_timeframe=request.canonical_timeframe,
            status=ResolutionStatus.UNSUPPORTED,
            reason="no Dukascopy timeframe mapping defined in skeleton",
        )
