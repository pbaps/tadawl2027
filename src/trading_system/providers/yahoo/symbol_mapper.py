"""Yahoo Finance symbol mapping skeleton.

The mappings below are representative examples only. This module provides
mapping infrastructure without a complete production symbol table or remote
symbol lookup.
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Mapping

from trading_system.providers.base import ResolutionStatus, SymbolResolution, SymbolResolutionRequest

from .capabilities import YAHOO_PROVIDER_ID

REPRESENTATIVE_SYMBOL_MAPPINGS: Mapping[str, str] = MappingProxyType(
    {
        "AAPL": "AAPL",
        "MSFT": "MSFT",
        "SPY": "SPY",
        "BTC/USD": "BTC-USD",
        "US10Y": "^TNX",
        "DXY": "DX-Y.NYB",
    }
)


class YahooSymbolMapper:
    """Static symbol mapper for representative Yahoo Finance examples."""

    provider_id = YAHOO_PROVIDER_ID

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
                reason="request provider_id does not match yahoo",
            )
        provider_symbol = self._mappings.get(request.canonical_symbol)
        if provider_symbol is None:
            return SymbolResolution(
                provider_id=self.provider_id,
                asset_id=request.asset_id,
                canonical_symbol=request.canonical_symbol,
                status=ResolutionStatus.UNMAPPED,
                reason="no representative Yahoo Finance mapping defined in skeleton",
            )
        return SymbolResolution(
            provider_id=self.provider_id,
            asset_id=request.asset_id,
            canonical_symbol=request.canonical_symbol,
            status=ResolutionStatus.RESOLVED,
            provider_symbol=provider_symbol,
            confidence=0.8,
            reason="representative static skeleton mapping; exchange suffixes may differ",
        )
