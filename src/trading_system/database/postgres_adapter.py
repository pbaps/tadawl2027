"""PostgreSQL connection adapter behind the database session boundary.

The adapter owns connection lifecycle only. It creates a SQLAlchemy engine,
opens and closes a connection, reports sanitized metadata, and can perform a
minimal connection-level health check. It deliberately does not perform data
loading, schema work, ORM persistence, statement execution for business data,
or transaction management.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, Callable
from uuid import uuid4

from sqlalchemy import URL, create_engine

from .postgres_events import PostgresConnectionEvent, PostgresConnectionEventType
from .postgres_models import (
    PostgresConnectionConfiguration,
    PostgresConnectionMetadata,
    PostgresConnectionState,
    PostgresHealthStatus,
)


class PostgresConnectionError(RuntimeError):
    """Raised when PostgreSQL connection lifecycle handling fails."""


CreateEngine = Callable[..., Any]


@dataclass(slots=True)
class PostgresConnectionAdapter:
    """PostgreSQL-specific connection lifecycle adapter."""

    configuration: PostgresConnectionConfiguration
    connection_id: str = field(default_factory=lambda: f"pg-connection-{uuid4()}")
    create_engine_fn: CreateEngine = field(default=create_engine, repr=False)
    state: PostgresConnectionState = PostgresConnectionState.CONFIGURED
    _engine: Any | None = field(default=None, init=False, repr=False)
    _connection: Any | None = field(default=None, init=False, repr=False)
    _metadata: PostgresConnectionMetadata | None = field(default=None, init=False, repr=False)
    _events: list[PostgresConnectionEvent] = field(default_factory=list, init=False, repr=False)

    def __post_init__(self) -> None:
        if not self.connection_id:
            raise ValueError("connection_id is required")
        self.state = PostgresConnectionState(self.state)

    @property
    def metadata(self) -> PostgresConnectionMetadata | None:
        """Return sanitized immutable connection metadata after open."""

        return self._metadata

    @property
    def events(self) -> tuple[PostgresConnectionEvent, ...]:
        """Return immutable event history."""

        return tuple(self._events)

    def open_connection(self) -> tuple[PostgresConnectionMetadata, PostgresConnectionEvent]:
        """Create an engine and open a PostgreSQL connection."""

        if self.state is PostgresConnectionState.OPEN:
            raise PostgresConnectionError("connection is already open")
        if self.state in (PostgresConnectionState.CLOSED, PostgresConnectionState.FAILED):
            raise PostgresConnectionError("terminal connection cannot be reopened")
        opened_at = datetime.now(UTC)
        try:
            self._engine = self.create_engine_fn(self._build_url(), connect_args=dict(self.configuration.connect_args))
            self._connection = self._engine.connect()
        except Exception as exc:
            self.state = PostgresConnectionState.FAILED
            event = PostgresConnectionEvent(
                event_type=PostgresConnectionEventType.CONNECTION_FAILED,
                connection_id=self.connection_id,
                occurred_at=datetime.now(UTC),
                message=self._safe_error_message(exc),
                metadata={"database": self.configuration.database, "host": self.configuration.host},
            )
            self._events.append(event)
            raise PostgresConnectionError(event.message or "PostgreSQL connection failed") from exc
        self.state = PostgresConnectionState.OPEN
        metadata = self._make_metadata(opened_at, state=PostgresConnectionState.OPEN)
        self._metadata = metadata
        event = PostgresConnectionEvent(
            event_type=PostgresConnectionEventType.CONNECTION_OPENED,
            connection_id=self.connection_id,
            occurred_at=opened_at,
            metadata={"database": metadata.database, "host": metadata.host, "state": metadata.state.value},
        )
        self._events.append(event)
        return metadata, event

    def close_connection(self) -> tuple[PostgresConnectionMetadata, PostgresConnectionEvent]:
        """Close the open PostgreSQL connection and dispose the engine if available."""

        if self.state is not PostgresConnectionState.OPEN or self._connection is None or self._metadata is None:
            raise PostgresConnectionError("only an open connection can be closed")
        closed_at = datetime.now(UTC)
        try:
            self._connection.close()
            if self._engine is not None and hasattr(self._engine, "dispose"):
                self._engine.dispose()
        finally:
            self._connection = None
            self._engine = None
        metadata = PostgresConnectionMetadata(
            connection_id=self.connection_id,
            backend="postgresql",
            database=self.configuration.database,
            host=self.configuration.host,
            port=self.configuration.port,
            user=self.configuration.user,
            state=PostgresConnectionState.CLOSED,
            created_at=self._metadata.created_at,
            closed_at=closed_at,
            health_status=self._metadata.health_status,
            configuration_metadata=self.configuration.sanitized_metadata(),
        )
        self.state = PostgresConnectionState.CLOSED
        self._metadata = metadata
        event = PostgresConnectionEvent(
            event_type=PostgresConnectionEventType.CONNECTION_CLOSED,
            connection_id=self.connection_id,
            occurred_at=closed_at,
            metadata={"database": metadata.database, "host": metadata.host, "state": metadata.state.value},
        )
        self._events.append(event)
        return metadata, event

    def health_check(self) -> tuple[PostgresHealthStatus, PostgresConnectionEvent]:
        """Perform a minimal connection-level health check without application statements."""

        checked_at = datetime.now(UTC)
        status = PostgresHealthStatus.HEALTHY if self.state is PostgresConnectionState.OPEN and self._connection is not None else PostgresHealthStatus.UNAVAILABLE
        if self._metadata is not None:
            self._metadata = PostgresConnectionMetadata(
                connection_id=self.connection_id,
                backend="postgresql",
                database=self.configuration.database,
                host=self.configuration.host,
                port=self.configuration.port,
                user=self.configuration.user,
                state=self.state,
                created_at=self._metadata.created_at,
                closed_at=self._metadata.closed_at,
                health_status=status,
                configuration_metadata=self.configuration.sanitized_metadata(),
            )
        event = PostgresConnectionEvent(
            event_type=PostgresConnectionEventType.HEALTH_CHECK_COMPLETED,
            connection_id=self.connection_id,
            occurred_at=checked_at,
            metadata={"health_status": status.value, "state": self.state.value},
        )
        self._events.append(event)
        return status, event

    def report_state(self) -> PostgresConnectionState:
        """Return the current connection lifecycle state."""

        return self.state

    def _build_url(self) -> URL:
        return URL.create(
            drivername=self.configuration.driver,
            username=self.configuration.user,
            password=self.configuration.password,
            host=self.configuration.host,
            port=self.configuration.port,
            database=self.configuration.database,
        )

    def _make_metadata(self, created_at: datetime, *, state: PostgresConnectionState) -> PostgresConnectionMetadata:
        return PostgresConnectionMetadata(
            connection_id=self.connection_id,
            backend="postgresql",
            database=self.configuration.database,
            host=self.configuration.host,
            port=self.configuration.port,
            user=self.configuration.user,
            state=state,
            created_at=created_at,
            health_status=PostgresHealthStatus.NOT_CHECKED,
            configuration_metadata=self.configuration.sanitized_metadata(),
        )

    def _safe_error_message(self, exc: Exception) -> str:
        message = str(exc) or exc.__class__.__name__
        password = self.configuration.password
        if password:
            message = message.replace(password, "<redacted>")
        return message
