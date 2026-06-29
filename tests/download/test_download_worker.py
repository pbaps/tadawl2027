from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path

import pytest

from trading_system.download.execution_contract import DownloadExecutionRequest, DownloadExecutionResult
from trading_system.download.execution_status import DownloadExecutionStatus
from trading_system.download.worker import DownloadExecutionContext, HistoricalDownloadWorker
from trading_system.download.worker_events import WorkerEventType
from trading_system.download.worker_state import InvalidWorkerStateTransition, WorkerState, validate_worker_transition


START = datetime(2024, 1, 1, tzinfo=UTC)
END = datetime(2024, 1, 2, tzinfo=UTC)
NOW = datetime(2024, 1, 3, tzinfo=UTC)


def make_request() -> DownloadExecutionRequest:
    return DownloadExecutionRequest(
        job_id="job-1",
        provider="dukascopy",
        asset_id="EURUSD",
        canonical_symbol="EUR/USD",
        provider_symbol="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        requested_at=NOW,
        contract_version="market-data-contract-v1",
    )


def test_worker_assigns_request_without_provider_execution() -> None:
    worker = HistoricalDownloadWorker("worker-1")
    context = worker.assign(make_request(), assigned_at=NOW)

    assert worker.state is WorkerState.ASSIGNED
    assert context.worker_id == "worker-1"
    assert context.job_id == "job-1"
    assert context.provider == "dukascopy"
    assert worker.events[-1].event_type is WorkerEventType.WORKER_ASSIGNED


def test_worker_lifecycle_to_completed_result() -> None:
    worker = HistoricalDownloadWorker("worker-1")
    worker.assign(make_request(), assigned_at=NOW)
    worker.prepare(occurred_at=NOW)
    worker.start(occurred_at=NOW)
    result = worker.complete(completed_at=NOW)

    assert worker.state is WorkerState.COMPLETED
    assert isinstance(result, DownloadExecutionResult)
    assert result.status is DownloadExecutionStatus.SUCCEEDED
    assert result.artifacts == ()
    assert [event.event_type for event in worker.events] == [
        WorkerEventType.WORKER_ASSIGNED,
        WorkerEventType.WORKER_STARTED,
        WorkerEventType.WORKER_COMPLETED,
    ]


def test_worker_can_fail_from_preparing() -> None:
    worker = HistoricalDownloadWorker("worker-1")
    worker.assign(make_request(), assigned_at=NOW)
    worker.prepare(occurred_at=NOW)
    result = worker.fail(reason="validation failed", failed_at=NOW)

    assert worker.state is WorkerState.FAILED
    assert result.status is DownloadExecutionStatus.FAILED
    assert result.error is not None
    assert result.error.message == "validation failed"
    assert worker.events[-1].event_type is WorkerEventType.WORKER_FAILED


def test_worker_can_cancel_before_execution() -> None:
    worker = HistoricalDownloadWorker("worker-1")
    worker.assign(make_request(), assigned_at=NOW)
    result = worker.cancel(reason="project stopped", cancelled_at=NOW)

    assert worker.state is WorkerState.CANCELLED
    assert result.status is DownloadExecutionStatus.CANCELLED
    assert worker.events[-1].event_type is WorkerEventType.WORKER_CANCELLED


def test_terminal_worker_state_is_protected() -> None:
    worker = HistoricalDownloadWorker("worker-1")
    worker.assign(make_request(), assigned_at=NOW)
    worker.cancel(cancelled_at=NOW)

    with pytest.raises(InvalidWorkerStateTransition):
        worker.prepare(occurred_at=NOW)


def test_invalid_worker_state_transitions_are_rejected() -> None:
    with pytest.raises(InvalidWorkerStateTransition):
        validate_worker_transition(WorkerState.IDLE, WorkerState.EXECUTING)
    with pytest.raises(InvalidWorkerStateTransition):
        validate_worker_transition(WorkerState.COMPLETED, WorkerState.FAILED)


def test_execution_context_is_immutable() -> None:
    context = DownloadExecutionContext(
        worker_id="worker-1",
        job_id="job-1",
        provider="dukascopy",
        execution_request=make_request(),
        assigned_at=NOW,
        state=WorkerState.ASSIGNED,
    )

    with pytest.raises(FrozenInstanceError):
        context.state = WorkerState.EXECUTING  # type: ignore[misc]


def test_context_rejects_mismatched_request() -> None:
    with pytest.raises(ValueError, match="job_id"):
        DownloadExecutionContext(
            worker_id="worker-1",
            job_id="job-2",
            provider="dukascopy",
            execution_request=make_request(),
            assigned_at=NOW,
            state=WorkerState.ASSIGNED,
        )


def test_worker_requires_utc_assignment_time() -> None:
    worker = HistoricalDownloadWorker("worker-1")
    naive = datetime(2024, 1, 3)

    with pytest.raises(ValueError, match="UTC"):
        worker.assign(make_request(), assigned_at=naive)


def test_not_started_result_has_no_side_effects() -> None:
    worker = HistoricalDownloadWorker("worker-1")
    result = worker.produce_not_started_result(make_request())

    assert result.status is DownloadExecutionStatus.NOT_STARTED
    assert worker.context is None
    assert worker.events == ()


def test_worker_module_does_not_import_forbidden_runtime_dependencies() -> None:
    root = Path(__file__).resolve().parents[2]
    worker_sources = [
        root / "src/trading_system/download/worker.py",
        root / "src/trading_system/download/worker_state.py",
        root / "src/trading_system/download/worker_events.py",
    ]
    forbidden = (
        "requests",
        "httpx",
        "aiohttp",
        "MetaTrader5",
        "yfinance",
        "yahooquery",
        "psycopg",
        "sqlalchemy.create_engine",
        "open(",
        "Path(",
        "Thread",
        "Process",
        "multiprocessing",
        "csv.",
        "parquet",
    )
    combined = "\n".join(path.read_text() for path in worker_sources)
    assert not any(token in combined for token in forbidden)
