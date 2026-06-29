"""Immutable database session boundary models.

WO-026 introduces session lifecycle metadata only. These models do not execute
statements, create schema objects, persist ORM objects, touch files, communicate
with providers, or implement trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping


class DatabaseSessionState(StrEnum):
    """Provider-independent database session lifecycle states."""

    CONFIGURED = "configured"
    OPEN = "open"
    CLOSED = "closed"
    FAILED = "failed"


def require_utc(value: datetime, field_name: str) -> None:
    """Validate that a datetime is timezone-aware UTC."""

    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


@dataclass(frozen=True, slots=True)
class DatabaseSessionConfiguration:
    """Immutable configuration metadata for opening a logical session."""

    backend_identifier: str
    environment: str
    database_role: str
    configuration_metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("backend_identifier", "environment", "database_role"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} is required")
        object.__setattr__(self, "configuration_metadata", MappingProxyType(dict(self.configuration_metadata)))


@dataclass(frozen=True, slots=True)
class DatabaseSessionMetadata:
    """Immutable database session metadata."""

    session_id: str
    created_at: datetime
    state: DatabaseSessionState
    backend_identifier: str
    configuration_metadata: Mapping[str, Any] = field(default_factory=dict)
    closed_at: datetime | None = None

    def __post_init__(self) -> None:
        if not self.session_id:
            raise ValueError("session_id is required")
        if not self.backend_identifier:
            raise ValueError("backend_identifier is required")
        require_utc(self.created_at, "created_at")
        if self.closed_at is not None:
            require_utc(self.closed_at, "closed_at")
            if self.closed_at < self.created_at:
                raise ValueError("closed_at must not be earlier than created_at")
        object.__setattr__(self, "state", DatabaseSessionState(self.state))
        object.__setattr__(self, "configuration_metadata", MappingProxyType(dict(self.configuration_metadata)))
