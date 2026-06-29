"""Database session boundary.

The boundary manages logical session lifecycle only. It does not execute database
statements, create schema objects, run migrations, persist ORM objects, manage
pools, touch files, communicate with providers, or implement trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Any, Mapping
from uuid import uuid4

from .session_events import DatabaseSessionEvent, DatabaseSessionEventType
from .session_models import DatabaseSessionConfiguration, DatabaseSessionMetadata, DatabaseSessionState


class DatabaseSessionError(RuntimeError):
    """Raised when the session boundary receives an invalid lifecycle request."""


@dataclass(slots=True)
class DatabaseSessionBoundary:
    """Provider-independent session lifecycle boundary."""

    configuration: DatabaseSessionConfiguration
    session_id: str = field(default_factory=lambda: f"db-session-{uuid4()}")
    state: DatabaseSessionState = DatabaseSessionState.CONFIGURED
    _metadata: DatabaseSessionMetadata | None = field(default=None, init=False, repr=False)
    _events: list[DatabaseSessionEvent] = field(default_factory=list, init=False, repr=False)

    def __post_init__(self) -> None:
        if not self.session_id:
            raise ValueError("session_id is required")
        self.state = DatabaseSessionState(self.state)

    @property
    def metadata(self) -> DatabaseSessionMetadata | None:
        """Return immutable session metadata when a session has been opened."""

        return self._metadata

    @property
    def events(self) -> tuple[DatabaseSessionEvent, ...]:
        """Return immutable event history."""

        return tuple(self._events)

    def open_session(self) -> tuple[DatabaseSessionMetadata, DatabaseSessionEvent]:
        """Open a logical database session without executing statements."""

        if self.state is DatabaseSessionState.OPEN:
            raise DatabaseSessionError("session is already open")
        if self.state in (DatabaseSessionState.CLOSED, DatabaseSessionState.FAILED):
            raise DatabaseSessionError("terminal session cannot be reopened")
        try:
            created_at = datetime.now(UTC)
            metadata = DatabaseSessionMetadata(
                session_id=self.session_id,
                created_at=created_at,
                state=DatabaseSessionState.OPEN,
                backend_identifier=self.configuration.backend_identifier,
                configuration_metadata=self._safe_metadata(),
            )
        except Exception as exc:
            self.state = DatabaseSessionState.FAILED
            failed_at = datetime.now(UTC)
            event = DatabaseSessionEvent(
                event_type=DatabaseSessionEventType.SESSION_OPEN_FAILED,
                session_id=self.session_id,
                occurred_at=failed_at,
                backend_identifier=self.configuration.backend_identifier or "unknown",
                message=str(exc),
            )
            self._events.append(event)
            raise
        self.state = DatabaseSessionState.OPEN
        self._metadata = metadata
        event = DatabaseSessionEvent(
            event_type=DatabaseSessionEventType.SESSION_OPENED,
            session_id=self.session_id,
            occurred_at=created_at,
            backend_identifier=self.configuration.backend_identifier,
            metadata={"environment": self.configuration.environment, "database_role": self.configuration.database_role},
        )
        self._events.append(event)
        return metadata, event

    def close_session(self) -> tuple[DatabaseSessionMetadata, DatabaseSessionEvent]:
        """Close an open logical session."""

        if self.state is not DatabaseSessionState.OPEN or self._metadata is None:
            raise DatabaseSessionError("only an open session can be closed")
        closed_at = datetime.now(UTC)
        metadata = DatabaseSessionMetadata(
            session_id=self.session_id,
            created_at=self._metadata.created_at,
            state=DatabaseSessionState.CLOSED,
            backend_identifier=self._metadata.backend_identifier,
            configuration_metadata=self._metadata.configuration_metadata,
            closed_at=closed_at,
        )
        self.state = DatabaseSessionState.CLOSED
        self._metadata = metadata
        event = DatabaseSessionEvent(
            event_type=DatabaseSessionEventType.SESSION_CLOSED,
            session_id=self.session_id,
            occurred_at=closed_at,
            backend_identifier=metadata.backend_identifier,
            metadata={"previous_state": DatabaseSessionState.OPEN.value},
        )
        self._events.append(event)
        return metadata, event

    def report_state(self) -> DatabaseSessionState:
        """Return the current logical session state."""

        return self.state

    def _safe_metadata(self) -> Mapping[str, Any]:
        metadata = dict(self.configuration.configuration_metadata)
        return MappingProxyType(metadata)
