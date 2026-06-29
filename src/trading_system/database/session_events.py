"""Immutable database session lifecycle events.

Events are metadata-only records. There is no event bus or persistence in
WO-026.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .session_models import require_utc


class DatabaseSessionEventType(StrEnum):
    """Database session event names."""

    SESSION_OPENED = "session_opened"
    SESSION_CLOSED = "session_closed"
    SESSION_OPEN_FAILED = "session_open_failed"


@dataclass(frozen=True, slots=True)
class DatabaseSessionEvent:
    """Immutable database session event."""

    event_type: DatabaseSessionEventType
    session_id: str
    occurred_at: datetime
    backend_identifier: str
    message: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.session_id:
            raise ValueError("session_id is required")
        if not self.backend_identifier:
            raise ValueError("backend_identifier is required")
        require_utc(self.occurred_at, "occurred_at")
        object.__setattr__(self, "event_type", DatabaseSessionEventType(self.event_type))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
