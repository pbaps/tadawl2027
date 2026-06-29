"""MetaTrader 5 symbol mapping skeleton.

The mappings below are representative examples only. MT5 symbols are broker
specific, so this module provides mapping infrastructure without a complete
broker symbol table or terminal lookup.
"""

from __future__ import annotations

from types import MappingProxyType
from typing import Mapping

from trading_system.providers.base import ResolutionStatus, SymbolResolution, SymbolResolutionRequest

from .capabilities import MT5_PROVIDER_ID

REPRESENTATIVE_SYMBOL_MAPPINGS: Mapping[str, str] = MappingProxyType(
    {
        "EUR/USD": "EURUSD",
        "GBP/USD": "GBPUSD",
        "USD/JPY": "USDJPY",
        "XAU/USD": "XAUUSD",
        "US500": "US500",
    }
)


class MT5SymbolMapper:
    """Static symbol mapper for representative MT5 examples."""

    provider_id = MT5_PROVIDER_ID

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
                reason="request provider_id does not match mt5",
            )
        provider_symbol = self._mappings.get(request.canonical_symbol)
        if provider_symbol is None:
            return SymbolResolution(
                provider_id=self.provider_id,
                asset_id=request.asset_id,
                canonical_symbol=request.canonical_symbol,
                status=ResolutionStatus.UNMAPPED,
                reason="no representative MT5 mapping defined in skeleton",
            )
        return SymbolResolution(
            provider_id=self.provider_id,
            asset_id=request.asset_id,
            canonical_symbol=request.canonical_symbol,
            status=ResolutionStatus.RESOLVED,
            provider_symbol=provider_symbol,
            confidence=0.8,
            reason="representative static skeleton mapping; broker suffixes may differ",
        )
