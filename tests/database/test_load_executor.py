from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path

from trading_system.database.load_contract import (
    LoadContractVersion,
    LoadMetadata,
    LoadRequest,
    LoadSource,
    LoadTarget,
)
from trading_system.database.load_execution_events import LoadExecutionEvent, LoadExecutionEventType
from trading_system.database.load_execution_models import LoadExecutionResult, LoadExecutionState
from trading_system.database.load_models import LoadStrategy, LoadValidationRequirement
from trading_system.database.load_plan import LoadPlan
from trading_system.database.loader import DatabaseLoader
from trading_system.database.load_executor import DatabaseLoadExecutor
from trading_system.database.postgres_adapter import PostgresConnectionAdapter
from trading_system.database.postgres_models import PostgresConnectionConfiguration, PostgresConnectionState
from trading_system.database.session import DatabaseSessionBoundary
from trading_system.database.session_models import DatabaseSessionConfiguration, DatabaseSessionState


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


def fake_create_engine(*args, **kwargs):
    return FakeEngine()


def failing_create_engine(*args, **kwargs):
    raise RuntimeError("connection unavailable")


def make_plan(*, approved: bool = True, integrity_status: str = "passed") -> LoadPlan:
    source = LoadSource(
        artifact_id="artifact-1",
        manifest_id="manifest-1",
        logical_reference="dukascopy/EURUSD/1m/2026/01/artifact.bin",
        integrity_status=integrity_status,
        record_count=2,
    )
    target = LoadTarget(schema_name="market_raw", table_name="raw_candle", logical_domain="raw_market_data")
    metadata = LoadMetadata(
        requested_by="test",
        requested_at=datetime.now(UTC),
        contract_version=LoadContractVersion("db-load-contract-v1"),
    )
    request = LoadRequest(load_id="load-1", source=source, target=target, metadata=metadata)
    return LoadPlan(
        plan_id="plan-1",
        load_request=request,
        source=source,
        destination=target,
        strategy=LoadStrategy.METADATA_ONLY,
        expected_record_count=2,
        validation_requirements=(
            LoadValidationRequirement.CONTRACT_VERSION,
            LoadValidationRequirement.INTEGRITY_PASSED,
            LoadValidationRequirement.TARGET_ALLOWED,
        ),
        planned_at=datetime.now(UTC),
        metadata={"approved": approved},
    )


def make_session_boundary() -> DatabaseSessionBoundary:
    return DatabaseSessionBoundary(
        configuration=DatabaseSessionConfiguration(
            backend_identifier="postgresql",
            environment="test",
            database_role="loader",
            configuration_metadata={"purpose": "unit-test"},
        )
    )


def make_adapter(create_engine_fn=fake_create_engine) -> PostgresConnectionAdapter:
    return PostgresConnectionAdapter(
        configuration=PostgresConnectionConfiguration(
            host="localhost",
            port=5432,
            database="trading_system_test",
            user="loader",
            password_source_indicator="env:TEST_DATABASE_PASSWORD",
            password="not-exported",
        ),
        create_engine_fn=create_engine_fn,
    )


def test_successful_preparation_lifecycle_closes_session_and_connection():
    plan = make_plan()
    loader = DatabaseLoader(loader_id="loader-1")
    session = make_session_boundary()
    adapter = make_adapter()

    result, events = DatabaseLoadExecutor(executor_id="executor-1").execute(
        plan,
        loader=loader,
        session_boundary=session,
        connection_adapter=adapter,
    )

    assert result.state is LoadExecutionState.COMPLETED
    assert result.outcome == "prepared"
    assert result.session_id == session.session_id
    assert result.connection_id == adapter.connection_id
    assert session.report_state() is DatabaseSessionState.CLOSED
    assert adapter.report_state() is PostgresConnectionState.CLOSED
    assert [event.event_type for event in events] == [
        LoadExecutionEventType.STARTED,
        LoadExecutionEventType.PREPARED,
        LoadExecutionEventType.COMPLETED,
    ]


def test_invalid_load_plan_is_rejected_without_opening_session_or_connection():
    plan = make_plan(approved=False)
    loader = DatabaseLoader(loader_id="loader-1")
    session = make_session_boundary()
    adapter = make_adapter()

    result, events = DatabaseLoadExecutor().execute(
        plan,
        loader=loader,
        session_boundary=session,
        connection_adapter=adapter,
    )

    assert result.state is LoadExecutionState.FAILED
    assert "approved" in (result.message or "")
    assert result.session_id is None
    assert result.connection_id is None
    assert session.report_state() is DatabaseSessionState.CONFIGURED
    assert adapter.report_state() is PostgresConnectionState.CONFIGURED
    assert events[-1].event_type is LoadExecutionEventType.FAILED


def test_adapter_failure_is_mapped_to_failed_result_and_session_is_closed():
    plan = make_plan()
    loader = DatabaseLoader(loader_id="loader-1")
    session = make_session_boundary()
    adapter = make_adapter(create_engine_fn=failing_create_engine)

    result, events = DatabaseLoadExecutor().execute(
        plan,
        loader=loader,
        session_boundary=session,
        connection_adapter=adapter,
    )

    assert result.state is LoadExecutionState.FAILED
    assert "connection unavailable" in (result.message or "")
    assert session.report_state() is DatabaseSessionState.CLOSED
    assert adapter.report_state() is PostgresConnectionState.FAILED
    assert events[-1].event_type is LoadExecutionEventType.FAILED


def test_execution_models_are_immutable():
    result = LoadExecutionResult(
        execution_id="exec-1",
        plan_id="plan-1",
        state=LoadExecutionState.COMPLETED,
        session_id="session-1",
        connection_id="connection-1",
        started_at=datetime.now(UTC),
        completed_at=datetime.now(UTC),
    )
    try:
        result.state = LoadExecutionState.FAILED
    except FrozenInstanceError:
        pass
    else:  # pragma: no cover
        raise AssertionError("result must be immutable")


def test_execution_events_are_immutable():
    event = LoadExecutionEvent(
        event_type=LoadExecutionEventType.STARTED,
        execution_id="exec-1",
        plan_id="plan-1",
        occurred_at=datetime.now(UTC),
    )
    try:
        event.message = "changed"
    except FrozenInstanceError:
        pass
    else:  # pragma: no cover
        raise AssertionError("event must be immutable")


def test_lifecycle_ordering_is_validated():
    started = datetime(2026, 1, 2, tzinfo=UTC)
    completed = datetime(2026, 1, 1, tzinfo=UTC)
    try:
        LoadExecutionResult(
            execution_id="exec-1",
            plan_id="plan-1",
            state=LoadExecutionState.COMPLETED,
            session_id="session-1",
            connection_id="connection-1",
            started_at=started,
            completed_at=completed,
        )
    except ValueError as exc:
        assert "completed_at" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("invalid lifecycle ordering must fail")


def test_forbidden_runtime_patterns_not_added_to_wo028_modules():
    project = Path(__file__).resolve().parents[2]
    files = [
        project / "src/trading_system/database/load_executor.py",
        project / "src/trading_system/database/load_execution_models.py",
        project / "src/trading_system/database/load_execution_events.py",
    ]
    forbidden = (
        "copy_expert(",
        "bulk_insert",
        "session.execute(",
        ".execute(",
        "commit(",
        "rollback(",
        "open(",
        "requests",
        "httpx",
        "aiohttp",
        "threading",
        "multiprocessing",
    )
    for file_path in files:
        text = file_path.read_text()
        for token in forbidden:
            assert token not in text
