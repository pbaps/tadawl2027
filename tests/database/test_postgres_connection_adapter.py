from __future__ import annotations

from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest
from sqlalchemy import URL

from trading_system.database.postgres_adapter import PostgresConnectionAdapter, PostgresConnectionError
from trading_system.database.postgres_events import PostgresConnectionEvent, PostgresConnectionEventType
from trading_system.database.postgres_models import (
    PostgresConnectionConfiguration,
    PostgresConnectionMetadata,
    PostgresConnectionState,
    PostgresHealthStatus,
)


class FakeConnection:
    def __init__(self) -> None:
        self.closed = False

    def close(self) -> None:
        self.closed = True


class FakeEngine:
    def __init__(self) -> None:
        self.connection = FakeConnection()
        self.disposed = False

    def connect(self) -> FakeConnection:
        return self.connection

    def dispose(self) -> None:
        self.disposed = True


class EngineFactory:
    def __init__(self) -> None:
        self.engine = FakeEngine()
        self.calls = []

    def __call__(self, url, **kwargs):
        self.calls.append((url, kwargs))
        return self.engine


def make_config(**overrides) -> PostgresConnectionConfiguration:
    values = {
        "host": "localhost",
        "port": 5432,
        "database": "market_data",
        "user": "loader",
        "password": "super-secret",
        "password_source_indicator": "env:TRADING_SYSTEM_DB_PASSWORD",
        "connect_args": {"application_name": "trading_system_tests"},
    }
    values.update(overrides)
    return PostgresConnectionConfiguration(**values)


def test_configuration_validates_required_fields_and_sanitizes_metadata() -> None:
    config = make_config()
    metadata = config.sanitized_metadata()

    assert metadata["backend"] == "postgresql"
    assert metadata["database"] == "market_data"
    assert "password" not in metadata
    assert "super-secret" not in repr(config)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("host", ""),
        ("port", 0),
        ("database", ""),
        ("user", ""),
        ("password_source_indicator", ""),
    ],
)
def test_configuration_rejects_missing_required_values(field: str, value) -> None:
    with pytest.raises(ValueError):
        make_config(**{field: value})


def test_configuration_rejects_secret_like_connect_arg_keys() -> None:
    with pytest.raises(ValueError):
        make_config(connect_args={"password_file": "bad"})


def test_open_connection_uses_injected_engine_factory_without_leaking_password() -> None:
    factory = EngineFactory()
    adapter = PostgresConnectionAdapter(configuration=make_config(), create_engine_fn=factory)

    metadata, event = adapter.open_connection()

    assert adapter.report_state() is PostgresConnectionState.OPEN
    assert metadata.state is PostgresConnectionState.OPEN
    assert metadata.health_status is PostgresHealthStatus.NOT_CHECKED
    assert event.event_type is PostgresConnectionEventType.CONNECTION_OPENED
    assert factory.calls
    url, kwargs = factory.calls[0]
    assert isinstance(url, URL)
    assert url.render_as_string(hide_password=True).endswith("@localhost:5432/market_data")
    assert "super-secret" not in repr(metadata)
    assert "super-secret" not in repr(event)
    assert kwargs["connect_args"] == {"application_name": "trading_system_tests"}


def test_close_connection_closes_connection_and_disposes_engine() -> None:
    factory = EngineFactory()
    adapter = PostgresConnectionAdapter(configuration=make_config(), create_engine_fn=factory)
    adapter.open_connection()

    metadata, event = adapter.close_connection()

    assert metadata.state is PostgresConnectionState.CLOSED
    assert metadata.closed_at is not None
    assert event.event_type is PostgresConnectionEventType.CONNECTION_CLOSED
    assert factory.engine.connection.closed is True
    assert factory.engine.disposed is True
    assert adapter.report_state() is PostgresConnectionState.CLOSED


def test_health_check_reports_healthy_only_for_open_connection() -> None:
    factory = EngineFactory()
    adapter = PostgresConnectionAdapter(configuration=make_config(), create_engine_fn=factory)

    status, event = adapter.health_check()
    assert status is PostgresHealthStatus.UNAVAILABLE
    assert event.event_type is PostgresConnectionEventType.HEALTH_CHECK_COMPLETED

    adapter.open_connection()
    status, event = adapter.health_check()
    assert status is PostgresHealthStatus.HEALTHY
    assert adapter.metadata is not None
    assert adapter.metadata.health_status is PostgresHealthStatus.HEALTHY


def test_open_failure_redacts_password_and_records_failed_event() -> None:
    def failing_factory(*args, **kwargs):
        raise RuntimeError("cannot connect with super-secret")

    adapter = PostgresConnectionAdapter(configuration=make_config(), create_engine_fn=failing_factory)

    with pytest.raises(PostgresConnectionError) as excinfo:
        adapter.open_connection()

    assert "super-secret" not in str(excinfo.value)
    assert adapter.report_state() is PostgresConnectionState.FAILED
    assert adapter.events[-1].event_type is PostgresConnectionEventType.CONNECTION_FAILED
    assert "super-secret" not in repr(adapter.events[-1])


def test_terminal_connection_cannot_reopen() -> None:
    adapter = PostgresConnectionAdapter(configuration=make_config(), create_engine_fn=EngineFactory())
    adapter.open_connection()
    adapter.close_connection()

    with pytest.raises(PostgresConnectionError):
        adapter.open_connection()


def test_metadata_and_events_are_immutable() -> None:
    adapter = PostgresConnectionAdapter(configuration=make_config(), create_engine_fn=EngineFactory())
    metadata, event = adapter.open_connection()

    with pytest.raises(FrozenInstanceError):
        metadata.state = PostgresConnectionState.CLOSED
    with pytest.raises(FrozenInstanceError):
        event.message = "changed"
    with pytest.raises(TypeError):
        metadata.configuration_metadata["new"] = "value"
    with pytest.raises(TypeError):
        event.metadata["new"] = "value"


def test_event_rejects_secret_like_metadata_keys() -> None:
    from datetime import UTC, datetime

    with pytest.raises(ValueError):
        PostgresConnectionEvent(
            event_type=PostgresConnectionEventType.CONNECTION_FAILED,
            connection_id="pg-1",
            occurred_at=datetime.now(UTC),
            metadata={"secret_value": "bad"},
        )


def test_metadata_rejects_secret_like_configuration_keys() -> None:
    from datetime import UTC, datetime

    with pytest.raises(ValueError):
        PostgresConnectionMetadata(
            connection_id="pg-1",
            backend="postgresql",
            database="db",
            host="localhost",
            port=5432,
            user="u",
            state=PostgresConnectionState.OPEN,
            created_at=datetime.now(UTC),
            configuration_metadata={"api_token": "bad"},
        )


def test_no_forbidden_database_execution_terms_in_postgres_adapter_source() -> None:
    source = Path("src/trading_system/database/postgres_adapter.py").read_text()
    forbidden_terms = [
        ".execute(",
        "copy_expert",
        "upsert",
        "insert(",
        "update(",
        "delete(",
        ".begin(",
        "sessionmaker",
    ]
    lowered = source.lower()
    for term in forbidden_terms:
        assert term not in lowered
