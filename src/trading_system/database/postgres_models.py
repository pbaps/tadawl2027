"""Immutable PostgreSQL connection lifecycle models.

WO-027 introduces PostgreSQL connection lifecycle support behind the approved
session boundary. These models expose sanitized metadata only and do not load
application data or persist ORM objects.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .session_models import require_utc


class PostgresConnectionState(StrEnum):
    """PostgreSQL connection lifecycle states."""

    CONFIGURED = "configured"
    OPEN = "open"
    CLOSED = "closed"
    FAILED = "failed"


class PostgresHealthStatus(StrEnum):
    """Provider-independent PostgreSQL connection health statuses."""

    NOT_CHECKED = "not_checked"
    HEALTHY = "healthy"
    UNAVAILABLE = "unavailable"


_SECRET_KEY_FRAGMENTS = ("password", "passwd", "pwd", "secret", "token", "credential")


def _contains_secret_like_key(key: str) -> bool:
    normalized = key.lower().replace("-", "_")
    return any(fragment in normalized for fragment in _SECRET_KEY_FRAGMENTS)


def sanitize_mapping(metadata: Mapping[str, Any]) -> Mapping[str, Any]:
    """Return immutable metadata after rejecting secret-like keys."""

    sanitized: dict[str, Any] = {}
    allowed_secret_descriptor_keys = {"password_source_indicator"}
    for key, value in metadata.items():
        key_text = str(key)
        if key_text not in allowed_secret_descriptor_keys and _contains_secret_like_key(key_text):
            raise ValueError("metadata must not contain secret-like keys")
        sanitized[key_text] = value
    return MappingProxyType(sanitized)


@dataclass(frozen=True, slots=True)
class PostgresConnectionConfiguration:
    """Immutable PostgreSQL connection configuration.

    The password value is allowed only as an input to engine creation and is
    deliberately excluded from metadata, events, and representations.
    """

    host: str
    port: int
    database: str
    user: str
    password_source_indicator: str
    password: str | None = field(default=None, repr=False, compare=False)
    driver: str = "postgresql+psycopg"
    connect_args: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("host", "database", "user", "password_source_indicator", "driver"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} is required")
        if not isinstance(self.port, int) or self.port <= 0 or self.port > 65535:
            raise ValueError("port must be a valid TCP port")
        if not self.driver.startswith("postgresql"):
            raise ValueError("driver must be a PostgreSQL SQLAlchemy dialect")
        object.__setattr__(self, "connect_args", sanitize_mapping(self.connect_args))

    def sanitized_metadata(self) -> Mapping[str, Any]:
        """Return immutable metadata that excludes credentials."""

        return MappingProxyType(
            {
                "backend": "postgresql",
                "host": self.host,
                "port": self.port,
                "database": self.database,
                "user": self.user,
                "password_source_indicator": self.password_source_indicator,
                "driver": self.driver,
            }
        )


@dataclass(frozen=True, slots=True)
class PostgresConnectionMetadata:
    """Immutable sanitized PostgreSQL connection metadata."""

    connection_id: str
    backend: str
    database: str
    host: str
    port: int
    user: str
    state: PostgresConnectionState
    created_at: datetime
    closed_at: datetime | None = None
    health_status: PostgresHealthStatus = PostgresHealthStatus.NOT_CHECKED
    configuration_metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("connection_id", "backend", "database", "host", "user"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} is required")
        if self.backend != "postgresql":
            raise ValueError("backend must be postgresql")
        if not isinstance(self.port, int) or self.port <= 0 or self.port > 65535:
            raise ValueError("port must be a valid TCP port")
        require_utc(self.created_at, "created_at")
        if self.closed_at is not None:
            require_utc(self.closed_at, "closed_at")
            if self.closed_at < self.created_at:
                raise ValueError("closed_at must not be earlier than created_at")
        object.__setattr__(self, "state", PostgresConnectionState(self.state))
        object.__setattr__(self, "health_status", PostgresHealthStatus(self.health_status))
        object.__setattr__(self, "configuration_metadata", sanitize_mapping(self.configuration_metadata))
