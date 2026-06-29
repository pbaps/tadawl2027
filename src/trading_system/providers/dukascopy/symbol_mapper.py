"""Dukascopy symbol mapping skeleton.

The mappings below are representative examples only. This module provides the
mapping infrastructure used by the skeleton adapter and does not attempt to
populate a complete symbol universe.
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Mapping

from trading_system.providers.base import ResolutionStatus, SymbolResolution, SymbolResolutionRequest

from .capabilities import DUKASCOPY_PROVIDER_ID

REPRESENTATIVE_SYMBOL_MAPPINGS: Mapping[str, str] = MappingProxyType(
    {
        "EUR/USD": "EURUSD",
        "GBP/USD": "GBPUSD",
        "USD/JPY": "USDJPY",
        "XAU/USD": "XAUUSD",
    }
)


class DukascopySymbolMapper:
    """Static symbol mapper for representative Dukascopy examples."""

    provider_id = DUKASCOPY_PROVIDER_ID

    def __init__(self, mappings: Mapping[str, str] | None = None) -> None:
        self._mappings = MappingProxyType(dict(mappings or REPRESENTATIVE_SYMBOL_MAPPINGS))

    @property
    def mappings(self) -> Mapping[str, str]:
        """Return immutable mapping definitions."""

        return self._mappings

    def resolve(self, request: SymbolResolutionRequest) -> SymbolResolution:
        """Resolve a canonical symbol using static example mappings only."""

        if request.provider_id != self.provider_id:
            return SymbolResolution(
                provider_id=self.provider_id,
                asset_id=request.asset_id,
                canonical_symbol=request.canonical_symbol,
                status=ResolutionStatus.UNSUPPORTED,
                reason="request provider_id does not match dukascopy",
            )
        provider_symbol = self._mappings.get(request.canonical_symbol)
        if provider_symbol is None:
            return SymbolResolution(
                provider_id=self.provider_id,
                asset_id=request.asset_id,
                canonical_symbol=request.canonical_symbol,
                status=ResolutionStatus.UNMAPPED,
                reason="no representative Dukascopy mapping defined in skeleton",
            )
        return SymbolResolution(
            provider_id=self.provider_id,
            asset_id=request.asset_id,
            canonical_symbol=request.canonical_symbol,
            status=ResolutionStatus.RESOLVED,
            provider_symbol=provider_symbol,
            confidence=1.0,
            reason="representative static skeleton mapping",
        )
