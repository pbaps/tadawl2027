"""Immutable archive integrity verification events."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .storage_models import require_utc, validate_logical_reference


class ArchiveIntegrityEventType(StrEnum):
    """Archive integrity event types."""

    ARCHIVE_INTEGRITY_STARTED = "ArchiveIntegrityStarted"
    ARCHIVE_INTEGRITY_PASSED = "ArchiveIntegrityPassed"
    ARCHIVE_INTEGRITY_FAILED = "ArchiveIntegrityFailed"


@dataclass(frozen=True, slots=True)
class ArchiveIntegrityEvent:
    """Immutable archive integrity event record."""

    event_type: ArchiveIntegrityEventType
    artifact_id: str
    manifest_id: str
    logical_reference: str
    occurred_at: datetime
    message: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("artifact_id", "manifest_id", "logical_reference"):
            if not getattr(self, field_name):
                raise ValueError(f"{field_name} is required")
        validate_logical_reference(self.logical_reference)
        require_utc(self.occurred_at, "occurred_at")
        object.__setattr__(self, "event_type", ArchiveIntegrityEventType(self.event_type))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
