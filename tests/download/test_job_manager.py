"""Tests for WO-013 provider-independent historical download job manager."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path

import pytest

from trading_system.download import HistoricalDownloadJobManager, InMemoryJobQueue, JobState
from trading_system.download.job import HistoricalDownloadJob
from trading_system.download.job_events import JobEventType
from trading_system.download.job_state import InvalidJobStateTransition

NOW = datetime(2026, 6, 28, 12, 0, tzinfo=UTC)
START = datetime(2026, 1, 1, tzinfo=UTC)
END = datetime(2026, 1, 2, tzinfo=UTC)
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def make_job(*, job_id: str = "job-1", priority: int = 100, state: JobState = JobState.PENDING) -> HistoricalDownloadJob:
    return HistoricalDownloadJob(
        job_id=job_id,
        provider="dukascopy",
        asset="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        priority=priority,
        state=state,
        created_at=NOW,
    )


def test_job_is_immutable_and_requires_utc() -> None:
    job = make_job()

    with pytest.raises(FrozenInstanceError):
        job.state = JobState.QUEUED  # type: ignore[misc]

    with pytest.raises(ValueError, match="start_time must be timezone-aware UTC"):
        HistoricalDownloadJob(
            job_id="bad-time",
            provider="dukascopy",
            asset="EURUSD",
            timeframe="1m",
            start_time=datetime(2026, 1, 1),
            end_time=END,
            priority=1,
            state=JobState.PENDING,
            created_at=NOW,
        )


def test_valid_lifecycle_transitions() -> None:
    pending = make_job()
    queued = pending.transition_to(JobState.QUEUED)
    running = queued.transition_to(JobState.RUNNING)
    completed = running.transition_to(JobState.COMPLETED)

    assert completed.state is JobState.COMPLETED


def test_invalid_lifecycle_transitions_are_rejected() -> None:
    pending = make_job()

    with pytest.raises(InvalidJobStateTransition):
        pending.transition_to(JobState.COMPLETED)

    completed = pending.transition_to(JobState.QUEUED).transition_to(JobState.RUNNING).transition_to(JobState.COMPLETED)
    with pytest.raises(InvalidJobStateTransition):
        completed.transition_to(JobState.QUEUED)


def test_queue_orders_by_priority_then_enqueue_order() -> None:
    queue = InMemoryJobQueue()
    first = make_job(job_id="first", priority=50).transition_to(JobState.QUEUED)
    second = make_job(job_id="second", priority=10).transition_to(JobState.QUEUED)
    third = make_job(job_id="third", priority=50).transition_to(JobState.QUEUED)

    queue.enqueue(first)
    queue.enqueue(second)
    queue.enqueue(third)

    assert queue.dequeue().job_id == "second"
    assert queue.dequeue().job_id == "first"
    assert queue.dequeue().job_id == "third"
    assert queue.dequeue() is None


def test_queue_rejects_non_queued_jobs() -> None:
    queue = InMemoryJobQueue()

    with pytest.raises(ValueError, match="only queued jobs"):
        queue.enqueue(make_job())


def test_job_manager_create_enqueue_dequeue_complete_events() -> None:
    manager = HistoricalDownloadJobManager()
    job = manager.create_job(
        job_id="job-a",
        provider="dukascopy",
        asset="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        priority=20,
        created_at=NOW,
    )

    assert job.state is JobState.PENDING
    assert manager.enqueue("job-a", occurred_at=NOW).state is JobState.QUEUED
    running = manager.dequeue(occurred_at=NOW)
    assert running is not None
    assert running.state is JobState.RUNNING
    assert manager.complete("job-a", occurred_at=NOW).state is JobState.COMPLETED
    assert [event.event_type for event in manager.events] == [
        JobEventType.JOB_CREATED,
        JobEventType.JOB_QUEUED,
        JobEventType.JOB_STARTED,
        JobEventType.JOB_COMPLETED,
    ]


def test_job_manager_fail_and_retry_behavior() -> None:
    manager = HistoricalDownloadJobManager()
    job = manager.create_job(
        provider="dukascopy",
        asset="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        created_at=NOW,
        max_attempts=2,
    )
    manager.enqueue(job.job_id, occurred_at=NOW)
    running = manager.dequeue(occurred_at=NOW)
    assert running is not None
    failed = manager.fail(running.job_id, reason="sample failure", occurred_at=NOW)
    assert failed.state is JobState.FAILED

    retried = manager.retry(failed.job_id, occurred_at=NOW)
    assert retried.state is JobState.QUEUED
    assert retried.attempt == 1


def test_retry_rejects_non_failed_or_exhausted_jobs() -> None:
    manager = HistoricalDownloadJobManager()
    pending = manager.create_job(
        provider="dukascopy",
        asset="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        created_at=NOW,
    )

    with pytest.raises(ValueError, match="only failed jobs"):
        manager.retry(pending.job_id)

    exhausted = make_job(job_id="exhausted", state=JobState.FAILED)
    exhausted = HistoricalDownloadJob(
        job_id=exhausted.job_id,
        provider=exhausted.provider,
        asset=exhausted.asset,
        timeframe=exhausted.timeframe,
        start_time=exhausted.start_time,
        end_time=exhausted.end_time,
        priority=exhausted.priority,
        state=JobState.FAILED,
        created_at=exhausted.created_at,
        attempt=3,
        max_attempts=3,
    )
    manager._jobs[exhausted.job_id] = exhausted  # metadata-level setup; not public API behavior
    with pytest.raises(ValueError, match="attempts exhausted"):
        manager.retry(exhausted.job_id)


def test_cancel_behavior() -> None:
    manager = HistoricalDownloadJobManager()
    job = manager.create_job(
        provider="dukascopy",
        asset="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        created_at=NOW,
    )

    cancelled = manager.cancel(job.job_id, reason="not needed", occurred_at=NOW)
    assert cancelled.state is JobState.CANCELLED
    assert manager.events[-1].event_type is JobEventType.JOB_CANCELLED


def test_job_manager_has_no_provider_interaction_contract() -> None:
    manager = HistoricalDownloadJobManager()
    public_names = {name for name in dir(manager) if not name.startswith("_")}

    assert "download_history" not in public_names
    assert "download_ticks" not in public_names
    assert "fetch_metadata" not in public_names
    assert "provider" not in public_names


def test_download_package_contains_no_forbidden_runtime_imports() -> None:
    forbidden = (
        "import requests",
        "import httpx",
        "import aiohttp",
        "import MetaTrader5",
        "import yfinance",
        "import yahooquery",
        "import psycopg",
        "import psycopg2",
        "import threading",
        "import multiprocessing",
    )
    download_files = sorted((PROJECT_ROOT / "src" / "trading_system" / "download").glob("*.py"))
    combined = "\n".join(path.read_text() for path in download_files)

    for token in forbidden:
        assert token not in combined


def test_cancelled_queued_job_is_skipped_by_dequeue() -> None:
    manager = HistoricalDownloadJobManager()
    cancelled_job = manager.create_job(
        job_id="cancelled-queued",
        provider="dukascopy",
        asset="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        priority=1,
        created_at=NOW,
    )
    valid_job = manager.create_job(
        job_id="valid-queued",
        provider="dukascopy",
        asset="GBPUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        priority=2,
        created_at=NOW,
    )

    manager.enqueue(cancelled_job.job_id, occurred_at=NOW)
    manager.enqueue(valid_job.job_id, occurred_at=NOW)
    manager.cancel(cancelled_job.job_id, reason="cancel before run", occurred_at=NOW)

    running = manager.dequeue(occurred_at=NOW)

    assert running is not None
    assert running.job_id == valid_job.job_id
    assert running.state is JobState.RUNNING
    assert manager.get_job(cancelled_job.job_id).state is JobState.CANCELLED


def test_cancelled_job_remains_terminal_after_stale_queue_entry() -> None:
    manager = HistoricalDownloadJobManager()
    job = manager.create_job(
        job_id="terminal-cancelled",
        provider="dukascopy",
        asset="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        priority=1,
        created_at=NOW,
    )

    manager.enqueue(job.job_id, occurred_at=NOW)
    manager.cancel(job.job_id, reason="cancel before dequeue", occurred_at=NOW)

    assert manager.dequeue(occurred_at=NOW) is None
    assert manager.get_job(job.job_id).state is JobState.CANCELLED
    with pytest.raises(InvalidJobStateTransition):
        manager.get_job(job.job_id).transition_to(JobState.RUNNING)


def test_job_cancelled_event_is_never_followed_by_started_for_same_job() -> None:
    manager = HistoricalDownloadJobManager()
    job = manager.create_job(
        job_id="cancel-event-order",
        provider="dukascopy",
        asset="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        priority=1,
        created_at=NOW,
    )

    manager.enqueue(job.job_id, occurred_at=NOW)
    manager.cancel(job.job_id, reason="cancel before run", occurred_at=NOW)
    assert manager.dequeue(occurred_at=NOW) is None

    event_types_for_job = [
        event.event_type
        for event in manager.events
        if event.job_id == job.job_id
    ]
    assert JobEventType.JOB_CANCELLED in event_types_for_job
    cancelled_index = event_types_for_job.index(JobEventType.JOB_CANCELLED)
    assert JobEventType.JOB_STARTED not in event_types_for_job[cancelled_index + 1 :]


def test_stale_queue_entries_are_skipped_until_current_queued_job() -> None:
    manager = HistoricalDownloadJobManager()
    stale = manager.create_job(
        job_id="stale-entry",
        provider="dukascopy",
        asset="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        priority=1,
        created_at=NOW,
    )
    current = manager.create_job(
        job_id="current-entry",
        provider="dukascopy",
        asset="USDJPY",
        timeframe="1m",
        start_time=START,
        end_time=END,
        priority=2,
        created_at=NOW,
    )

    manager.enqueue(stale.job_id, occurred_at=NOW)
    manager.enqueue(current.job_id, occurred_at=NOW)
    manager.cancel(stale.job_id, reason="stale snapshot", occurred_at=NOW)

    running = manager.dequeue(occurred_at=NOW)

    assert running is not None
    assert running.job_id == current.job_id
    assert manager.get_job(stale.job_id).state is JobState.CANCELLED


def test_existing_valid_queue_behavior_still_starts_next_queued_job() -> None:
    manager = HistoricalDownloadJobManager()
    job = manager.create_job(
        job_id="valid-existing-behavior",
        provider="dukascopy",
        asset="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        priority=1,
        created_at=NOW,
    )

    manager.enqueue(job.job_id, occurred_at=NOW)
    running = manager.dequeue(occurred_at=NOW)

    assert running is not None
    assert running.job_id == job.job_id
    assert running.state is JobState.RUNNING
    assert manager.events[-1].event_type is JobEventType.JOB_STARTED
