"""Immutable PostgreSQL connection events."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .postgres_models import sanitize_mapping
from .session_models import require_utc


class PostgresConnectionEventType(StrEnum):
    """Event names emitted by the PostgreSQL connection adapter."""

    CONNECTION_OPENED = "postgres_connection_opened"
    CONNECTION_CLOSED = "postgres_connection_closed"
    CONNECTION_FAILED = "postgres_connection_failed"
    HEALTH_CHECK_COMPLETED = "postgres_health_check_completed"


@dataclass(frozen=True, slots=True)
class PostgresConnectionEvent:
    """Immutable PostgreSQL connection lifecycle event."""

    event_type: PostgresConnectionEventType
    connection_id: str
    occurred_at: datetime
    backend: str = "postgresql"
    message: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.connection_id:
            raise ValueError("connection_id is required")
        if self.backend != "postgresql":
            raise ValueError("backend must be postgresql")
        require_utc(self.occurred_at, "occurred_at")
        object.__setattr__(self, "event_type", PostgresConnectionEventType(self.event_type))
        object.__setattr__(self, "metadata", sanitize_mapping(self.metadata))
