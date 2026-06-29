"""Static Yahoo Finance capability declaration for the adapter skeleton.

This module declares architectural capabilities only. It performs no runtime
capability detection, network access, authentication, or third-party finance
client imports.
"""

from __future__ import annotations

from trading_system.providers.base import Capability, CapabilitySet, HistoryDepth, ProviderCapabilities

YAHOO_PROVIDER_ID = "yahoo"
YAHOO_CONTRACT_VERSION = "provider-interface-contract/v1"


YAHOO_CAPABILITIES = ProviderCapabilities(
    provider_id=YAHOO_PROVIDER_ID,
    contract_version=YAHOO_CONTRACT_VERSION,
    capabilities=CapabilitySet(
        frozenset(
            {
                Capability.HISTORICAL_CANDLES,
                Capability.MINUTE_HISTORY,
                Capability.DAILY_HISTORY,
                Capability.WEEKLY_HISTORY,
                Capability.MONTHLY_HISTORY,
                Capability.REAL_VOLUME,
                Capability.CORPORATE_ACTIONS,
                Capability.TRADING_CALENDAR,
                Capability.SYMBOL_SEARCH,
            }
        )
    ),
    supported_asset_classes=frozenset(
        {"crypto", "us_stocks", "us_sector_etfs", "non_us_etfs_stocks", "energy", "bonds", "currency_indexes"}
    ),
    supported_timeframes=frozenset({"1m", "5m", "15m", "1h", "1d", "1w", "1mo"}),
    history_depth=(
        HistoryDepth(timeframe="1m", description="limited and provider-policy dependent; provisional declaration only"),
        HistoryDepth(timeframe="1d", description="asset and listing dependent; provisional declaration only"),
    ),
    limitations=(
        "Skeleton declaration only; no online verification in WO-012.",
        "Intraday depth, availability, corporate actions, and volume semantics vary by symbol.",
        "Tick data, bid/ask history, and spread history are not declared in this skeleton.",
        "No third-party finance client import or network communication is implemented.",
    ),
    metadata={"stability": "Provisional", "source": "WO-012 static skeleton declaration"},
)


def get_yahoo_capabilities() -> ProviderCapabilities:
    """Return the static Yahoo Finance capability declaration."""

    return YAHOO_CAPABILITIES
