"""MetaTrader 5 timeframe mapping skeleton.

This module defines mapping infrastructure only. It contains no terminal calls,
no download logic, no aggregation implementation, and no provider communication.
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Mapping

from trading_system.providers.base import ResolutionStatus, TimeframeResolution, TimeframeResolutionRequest

from .capabilities import MT5_PROVIDER_ID

REPRESENTATIVE_TIMEFRAME_MAPPINGS: Mapping[str, str] = MappingProxyType(
    {
        "1m": "TIMEFRAME_M1",
        "5m": "TIMEFRAME_M5",
        "15m": "TIMEFRAME_M15",
        "1h": "TIMEFRAME_H1",
        "4h": "TIMEFRAME_H4",
        "1d": "TIMEFRAME_D1",
        "1w": "TIMEFRAME_W1",
        "1mo": "TIMEFRAME_MN1",
    }
)
UNSUPPORTED_SKELETON_TIMEFRAMES = frozenset({"tick"})


class MT5TimeframeMapper:
    """Static timeframe mapper for representative MT5 examples."""

    provider_id = MT5_PROVIDER_ID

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
                reason="request provider_id does not match mt5",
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
                reason="tick requests use the tick download contract, not candle timeframe mapping",
            )
        return TimeframeResolution(
            provider_id=self.provider_id,
            canonical_timeframe=request.canonical_timeframe,
            status=ResolutionStatus.UNSUPPORTED,
            reason="no MT5 timeframe mapping defined in skeleton",
        )
