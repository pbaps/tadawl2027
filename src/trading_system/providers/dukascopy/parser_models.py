"""Immutable Dukascopy parser contract models."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType
from typing import Any, Mapping


def require_utc(value: datetime, field_name: str) -> None:
    """Require timezone-aware UTC timestamps for parser models."""

    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


@dataclass(frozen=True, slots=True)
class DukascopyPayloadMetadata:
    """Metadata preserved for auditability while parsing Dukascopy payloads."""

    provider: str
    symbol: str
    timeframe: str
    response_format: str
    contract_version: str
    source_request_url: str | None = None
    content_type: str | None = None
    record_count: int | None = None
    received_at: datetime | None = None
    extra: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.received_at is not None:
            require_utc(self.received_at, "received_at")
        if self.record_count is not None and self.record_count < 0:
            raise ValueError("record_count must be non-negative")
        object.__setattr__(self, "extra", MappingProxyType(dict(self.extra)))


@dataclass(frozen=True, slots=True)
class DukascopyRawRecord:
    """Provider-neutral structural representation of one raw Dukascopy record."""

    timestamp_utc: datetime
    fields: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        require_utc(self.timestamp_utc, "timestamp_utc")
        object.__setattr__(self, "fields", MappingProxyType(dict(self.fields)))


@dataclass(frozen=True, slots=True)
class ParsedDukascopyResponse:
    """Validated parser output for raw Dukascopy response payloads."""

    provider: str
    symbol: str
    timeframe: str
    payload_metadata: DukascopyPayloadMetadata
    raw_records: tuple[DukascopyRawRecord, ...]
    parsed_at: datetime

    def __post_init__(self) -> None:
        require_utc(self.parsed_at, "parsed_at")
        object.__setattr__(self, "raw_records", tuple(self.raw_records))
