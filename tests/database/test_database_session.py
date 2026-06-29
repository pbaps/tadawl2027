from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path

import pytest

from trading_system.database import (
    DatabaseSessionBoundary,
    DatabaseSessionConfiguration,
    DatabaseSessionError,
    DatabaseSessionEvent,
    DatabaseSessionEventType,
    DatabaseSessionMetadata,
    DatabaseSessionState,
)

NOW = datetime(2026, 6, 29, 12, 0, tzinfo=UTC)


def config(**overrides):
    data = {
        "backend_identifier": "postgresql-metadata-boundary",
        "environment": "test",
        "database_role": "loader_preparation",
        "configuration_metadata": {"host_alias": "local-test", "database_alias": "trading_system_test"},
    }
    data.update(overrides)
    return DatabaseSessionConfiguration(**data)


def test_session_configuration_is_immutable() -> None:
    configuration = config()
    with pytest.raises(FrozenInstanceError):
        configuration.environment = "prod"  # type: ignore[misc]
    with pytest.raises(TypeError):
        configuration.configuration_metadata["host_alias"] = "changed"  # type: ignore[index]


def test_session_metadata_is_immutable_and_requires_utc() -> None:
    metadata = DatabaseSessionMetadata(
        session_id="session-1",
        created_at=NOW,
        state="open",
        backend_identifier="postgresql-metadata-boundary",
        configuration_metadata={"role": "loader"},
    )
    assert metadata.state is DatabaseSessionState.OPEN
    with pytest.raises(FrozenInstanceError):
        metadata.session_id = "changed"  # type: ignore[misc]
    with pytest.raises(TypeError):
        metadata.configuration_metadata["role"] = "changed"  # type: ignore[index]
    with pytest.raises(ValueError):
        DatabaseSessionMetadata(
            session_id="session-2",
            created_at=datetime(2026, 6, 29, 12, 0),
            state=DatabaseSessionState.OPEN,
            backend_identifier="postgresql-metadata-boundary",
        )


def test_session_events_are_immutable() -> None:
    event = DatabaseSessionEvent(
        event_type=DatabaseSessionEventType.SESSION_OPENED,
        session_id="session-1",
        occurred_at=NOW,
        backend_identifier="postgresql-metadata-boundary",
        metadata={"state": "open"},
    )
    with pytest.raises(FrozenInstanceError):
        event.message = "changed"  # type: ignore[misc]
    with pytest.raises(TypeError):
        event.metadata["state"] = "closed"  # type: ignore[index]


def test_invalid_configuration_rejected() -> None:
    with pytest.raises(ValueError):
        config(backend_identifier="")
    with pytest.raises(ValueError):
        config(environment="")
    with pytest.raises(ValueError):
        config(database_role="")


def test_open_close_lifecycle() -> None:
    boundary = DatabaseSessionBoundary(configuration=config(), session_id="session-1")
    opened_metadata, opened_event = boundary.open_session()
    assert opened_metadata.state is DatabaseSessionState.OPEN
    assert opened_event.event_type is DatabaseSessionEventType.SESSION_OPENED
    assert boundary.report_state() is DatabaseSessionState.OPEN

    closed_metadata, closed_event = boundary.close_session()
    assert closed_metadata.state is DatabaseSessionState.CLOSED
    assert closed_metadata.closed_at is not None
    assert closed_event.event_type is DatabaseSessionEventType.SESSION_CLOSED
    assert boundary.report_state() is DatabaseSessionState.CLOSED
    assert [event.event_type for event in boundary.events] == [
        DatabaseSessionEventType.SESSION_OPENED,
        DatabaseSessionEventType.SESSION_CLOSED,
    ]


def test_invalid_session_state_transitions_rejected() -> None:
    boundary = DatabaseSessionBoundary(configuration=config(), session_id="session-2")
    with pytest.raises(DatabaseSessionError):
        boundary.close_session()
    boundary.open_session()
    with pytest.raises(DatabaseSessionError):
        boundary.open_session()
    boundary.close_session()
    with pytest.raises(DatabaseSessionError):
        boundary.open_session()
    with pytest.raises(DatabaseSessionError):
        boundary.close_session()


def test_session_metadata_exposed_without_mutable_runtime_resource() -> None:
    boundary = DatabaseSessionBoundary(configuration=config(), session_id="session-3")
    assert boundary.metadata is None
    metadata, _ = boundary.open_session()
    assert boundary.metadata == metadata
    assert "host_alias" in metadata.configuration_metadata


def test_database_session_source_contains_no_forbidden_runtime_integrations() -> None:
    module_paths = [
        Path("src/trading_system/database/session.py"),
        Path("src/trading_system/database/session_models.py"),
        Path("src/trading_system/database/session_events.py"),
    ]
    combined = "\n".join(path.read_text(encoding="utf-8") for path in module_paths)
    forbidden = [
        "psycopg",
        "asyncpg",
        "create_engine",
        ".execute(",
        "COPY ",
        "UPSERT",
        "INSERT ",
        "UPDATE ",
        "DELETE ",
        "commit(",
        "rollback(",
        "begin(",
        "open(",
        "Path(",
        "import os",
        "subprocess",
        "threading",
        "multiprocessing",
        "requests",
        "httpx",
        "aiohttp",
    ]
    for token in forbidden:
        assert token not in combined
