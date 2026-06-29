"""Static MetaTrader 5 capability declaration for the adapter skeleton.

This module declares architectural capabilities only. It performs no runtime
capability detection, terminal checks, authentication, or MT5 terminal-package imports.
"""

from __future__ import annotations

from trading_system.providers.base import Capability, CapabilitySet, HistoryDepth, ProviderCapabilities

MT5_PROVIDER_ID = "mt5"
MT5_CONTRACT_VERSION = "provider-interface-contract/v1"


MT5_CAPABILITIES = ProviderCapabilities(
    provider_id=MT5_PROVIDER_ID,
    contract_version=MT5_CONTRACT_VERSION,
    capabilities=CapabilitySet(
        frozenset(
            {
                Capability.HISTORICAL_CANDLES,
                Capability.TICK_DATA,
                Capability.MINUTE_HISTORY,
                Capability.DAILY_HISTORY,
                Capability.WEEKLY_HISTORY,
                Capability.MONTHLY_HISTORY,
                Capability.BID_PRICES,
                Capability.ASK_PRICES,
                Capability.SPREAD,
                Capability.TICK_VOLUME,
                Capability.REAL_VOLUME,
                Capability.SYMBOL_SEARCH,
                Capability.TRADING_CALENDAR,
            }
        )
    ),
    supported_asset_classes=frozenset(
        {"forex", "crypto", "metals", "energy", "us_stocks", "indices", "bonds"}
    ),
    supported_timeframes=frozenset({"tick", "1m", "5m", "15m", "1h", "4h", "1d", "1w", "1mo"}),
    history_depth=(
        HistoryDepth(timeframe="tick", description="broker and terminal dependent; architectural declaration only"),
        HistoryDepth(timeframe="1m", description="broker and terminal dependent; architectural declaration only"),
    ),
    limitations=(
        "Skeleton declaration only; no online or terminal verification in WO-011.",
        "Symbols, volumes, and history depth are broker dependent.",
        "No MT5 terminal package import or terminal communication is implemented.",
    ),
    metadata={"stability": "Provisional", "source": "WO-011 static skeleton declaration"},
)


def get_mt5_capabilities() -> ProviderCapabilities:
    """Return the static MT5 capability declaration."""

    return MT5_CAPABILITIES
