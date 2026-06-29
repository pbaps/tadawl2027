"""Immutable events emitted by the archive write planner.

Events are metadata records only. There is no event bus, filesystem IO,
provider communication, database access, parsing, concurrency runtime, process runtime,
or trading logic in WO-022.
"""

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


class ArchiveWriteEventType(StrEnum):
    """Event types produced during archive write planning."""

    ARCHIVE_WRITE_PLANNED = "archive_write_planned"
    ARCHIVE_WRITE_PLANNING_FAILED = "archive_write_planning_failed"


@dataclass(frozen=True, slots=True)
class ArchiveWriteEvent:
    """Immutable event emitted by archive write planning."""

    event_type: ArchiveWriteEventType
    job_id: str
    artifact_id: str | None
    occurred_at: datetime
    message: str
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.job_id:
            raise ValueError("job_id is required")
        if not self.message:
            raise ValueError("message is required")
        _require_utc(self.occurred_at, "occurred_at")
        object.__setattr__(self, "event_type", ArchiveWriteEventType(self.event_type))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


def archive_write_planned(*, job_id: str, artifact_id: str, occurred_at: datetime, metadata: Mapping[str, Any] | None = None) -> ArchiveWriteEvent:
    """Create a successful planning event."""

    return ArchiveWriteEvent(
        event_type=ArchiveWriteEventType.ARCHIVE_WRITE_PLANNED,
        job_id=job_id,
        artifact_id=artifact_id,
        occurred_at=occurred_at,
        message="archive write planned",
        metadata=metadata or {},
    )


def archive_write_planning_failed(*, job_id: str, artifact_id: str | None, occurred_at: datetime, message: str, metadata: Mapping[str, Any] | None = None) -> ArchiveWriteEvent:
    """Create a failed planning event."""

    return ArchiveWriteEvent(
        event_type=ArchiveWriteEventType.ARCHIVE_WRITE_PLANNING_FAILED,
        job_id=job_id,
        artifact_id=artifact_id,
        occurred_at=occurred_at,
        message=message,
        metadata=metadata or {},
    )
