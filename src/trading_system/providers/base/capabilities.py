"""Provider capability model."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import Any, FrozenSet, Mapping


class Capability(StrEnum):
    """Provider-independent capability names."""

    HISTORICAL_CANDLES = "historical_candles"
    TICK_DATA = "tick_data"
    LIVE_STREAMING = "live_streaming"
    MINUTE_HISTORY = "minute_history"
    DAILY_HISTORY = "daily_history"
    WEEKLY_HISTORY = "weekly_history"
    MONTHLY_HISTORY = "monthly_history"
    BID_PRICES = "bid_prices"
    ASK_PRICES = "ask_prices"
    SPREAD = "spread"
    TICK_VOLUME = "tick_volume"
    REAL_VOLUME = "real_volume"
    CORPORATE_ACTIONS = "corporate_actions"
    TRADING_CALENDAR = "trading_calendar"
    SYMBOL_SEARCH = "symbol_search"


@dataclass(frozen=True, slots=True)
class CapabilitySet:
    """Immutable set of declared provider capabilities."""

    supported: FrozenSet[Capability] = frozenset()

    def supports(self, capability: Capability | str) -> bool:
        """Return whether a capability is declared as supported."""

        return Capability(capability) in self.supported

    def require(self, *capabilities: Capability | str) -> tuple[Capability, ...]:
        """Return unsupported capabilities from the requested set."""

        return tuple(Capability(item) for item in capabilities if not self.supports(item))


@dataclass(frozen=True, slots=True)
class HistoryDepth:
    """Provider-declared historical depth for a scoped capability."""

    timeframe: str
    start: str | None = None
    end: str | None = None
    description: str | None = None


@dataclass(frozen=True, slots=True)
class ProviderCapabilities:
    """Capability declaration returned by provider adapters."""

    provider_id: str
    contract_version: str
    capabilities: CapabilitySet
    supported_asset_classes: FrozenSet[str] = frozenset()
    supported_timeframes: FrozenSet[str] = frozenset()
    history_depth: tuple[HistoryDepth, ...] = ()
    limitations: tuple[str, ...] = ()
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "supported_asset_classes", frozenset(self.supported_asset_classes))
        object.__setattr__(self, "supported_timeframes", frozenset(self.supported_timeframes))
        object.__setattr__(self, "history_depth", tuple(self.history_depth))
        object.__setattr__(self, "limitations", tuple(self.limitations))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))

    def supports_all(self, *capabilities: Capability | str) -> bool:
        """Return true when all requested capabilities are supported."""

        return not self.capabilities.require(*capabilities)
