"""Provider-independent storage result models for raw archive writes.

WO-023 introduces a minimal storage boundary used by the raw archive writer.
The models are immutable metadata records. They do not implement retention,
checksum calculation, compression, database loading, concurrency, or trading
logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .archive_layout import validate_logical_path


class StorageWriteStatus(StrEnum):
    """Storage write status values."""

    WRITTEN = "written"
    FAILED = "failed"


def require_utc(value: datetime, field_name: str) -> None:
    """Validate that a datetime is timezone-aware UTC."""

    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


def validate_logical_reference(value: str, field_name: str = "logical_reference") -> None:
    """Validate a logical artifact reference, not an OS filesystem path."""

    validate_logical_path(value)


@dataclass(frozen=True, slots=True)
class StorageWriteRequest:
    """Immutable request to write bytes to a logical storage reference."""

    logical_reference: str
    payload_size: int
    requested_at: datetime
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        validate_logical_reference(self.logical_reference)
        if self.payload_size < 0:
            raise ValueError("payload_size must be non-negative")
        require_utc(self.requested_at, "requested_at")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class StorageWriteReceipt:
    """Immutable receipt returned by a storage implementation after writing bytes."""

    logical_reference: str
    bytes_written: int
    written_at: datetime
    status: StorageWriteStatus = StorageWriteStatus.WRITTEN
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        validate_logical_reference(self.logical_reference)
        if self.bytes_written < 0:
            raise ValueError("bytes_written must be non-negative")
        require_utc(self.written_at, "written_at")
        object.__setattr__(self, "status", StorageWriteStatus(self.status))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
