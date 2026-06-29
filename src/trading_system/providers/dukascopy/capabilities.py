"""Static Dukascopy capability declaration for the adapter skeleton.

This module declares architectural capabilities only. It performs no runtime
capability detection and does not contact Dukascopy.
"""

from __future__ import annotations

from trading_system.providers.base import Capability, CapabilitySet, HistoryDepth, ProviderCapabilities

DUKASCOPY_PROVIDER_ID = "dukascopy"
DUKASCOPY_CONTRACT_VERSION = "provider-interface-contract/v1"


DUKASCOPY_CAPABILITIES = ProviderCapabilities(
    provider_id=DUKASCOPY_PROVIDER_ID,
    contract_version=DUKASCOPY_CONTRACT_VERSION,
    capabilities=CapabilitySet(
        frozenset(
            {
                Capability.HISTORICAL_CANDLES,
                Capability.TICK_DATA,
                Capability.MINUTE_HISTORY,
                Capability.DAILY_HISTORY,
                Capability.BID_PRICES,
                Capability.ASK_PRICES,
                Capability.SPREAD,
                Capability.TICK_VOLUME,
            }
        )
    ),
    supported_asset_classes=frozenset({"forex", "metals", "energy", "currency_index"}),
    supported_timeframes=frozenset({"tick", "1m", "5m", "15m", "1h", "4h", "1d"}),
    history_depth=(
        HistoryDepth(timeframe="tick", description="architectural declaration only"),
        HistoryDepth(timeframe="1m", description="architectural declaration only"),
    ),
    limitations=(
        "Skeleton declaration only; no online verification in WO-010.",
        "Weekly and monthly candles require future aggregation policy.",
        "No runtime provider communication is implemented.",
    ),
    metadata={"stability": "Provisional", "source": "WO-010 static skeleton declaration"},
)


def get_dukascopy_capabilities() -> ProviderCapabilities:
    """Return the static Dukascopy capability declaration."""

    return DUKASCOPY_CAPABILITIES
