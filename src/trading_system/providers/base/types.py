"""Shared immutable provider SDK data structures."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping




def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


class ResolutionStatus(StrEnum):
    """Standard status for symbol/timeframe resolution."""

    RESOLVED = "resolved"
    UNSUPPORTED = "unsupported"
    AMBIGUOUS = "ambiguous"
    UNMAPPED = "unmapped"
    REQUIRES_AGGREGATION = "requires_aggregation"
    REQUIRES_PAID_PROVIDER = "requires_paid_provider"


class ArtifactKind(StrEnum):
    """Provider artifact kinds."""

    RAW_CANDLE_HISTORY = "raw_candle_history"
    RAW_TICK_HISTORY = "raw_tick_history"
    METADATA = "metadata"


@dataclass(frozen=True, slots=True)
class ProviderRuntimeContext:
    """Runtime context passed to provider lifecycle methods."""

    run_id: str
    contract_version: str
    requested_at: datetime
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _require_utc(self.requested_at, "requested_at")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class DateTimeRange:
    """UTC datetime range for provider requests."""

    start: datetime
    end: datetime

    def __post_init__(self) -> None:
        _require_utc(self.start, "DateTimeRange values")
        _require_utc(self.end, "DateTimeRange values")
        if self.start >= self.end:
            raise ValueError("DateTimeRange.start must be earlier than end")


@dataclass(frozen=True, slots=True)
class HistoricalDownloadRequest:
    """Request contract for historical candle artifacts."""

    asset_id: str
    canonical_symbol: str
    provider_symbol: str
    timeframe: str
    time_range: DateTimeRange
    contract_version: str
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class TickDownloadRequest:
    """Request contract for historical tick artifacts."""

    asset_id: str
    canonical_symbol: str
    provider_symbol: str
    time_range: DateTimeRange
    contract_version: str
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class ProviderArtifact:
    """Reference to a provider-produced artifact.

    This SDK foundation stores references only. It does not parse, download, or
    load artifacts.
    """

    artifact_id: str
    provider_id: str
    kind: ArtifactKind
    uri: str
    checksum: str | None = None
    created_at: datetime | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.created_at is not None:
            _require_utc(self.created_at, "created_at")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class ProviderMetadata:
    """Provider metadata required for auditability and reproducibility."""

    provider_id: str
    provider_name: str
    provider_version: str
    contract_version: str
    timezone: str
    supported_assets: tuple[str, ...] = ()
    supported_timeframes: tuple[str, ...] = ()
    history_depth: Mapping[str, str] = field(default_factory=dict)
    known_limitations: tuple[str, ...] = ()
    authentication_required: bool = False
    rate_limit_profile: str | None = None
    data_license_notes: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "supported_assets", tuple(self.supported_assets))
        object.__setattr__(self, "supported_timeframes", tuple(self.supported_timeframes))
        object.__setattr__(self, "history_depth", MappingProxyType(dict(self.history_depth)))
        object.__setattr__(self, "known_limitations", tuple(self.known_limitations))
