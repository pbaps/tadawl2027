"""Provider-independent historical download job manager."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime
from typing import Dict
from uuid import uuid4

from .job import HistoricalDownloadJob
from .job_events import (
    JobEvent,
    job_cancelled,
    job_completed,
    job_created,
    job_failed,
    job_queued,
    job_started,
)
from .job_queue import InMemoryJobQueue
from .job_state import JobState


class JobNotFound(KeyError):
    """Raised when a requested job is not managed by this manager."""


class DuplicateJob(ValueError):
    """Raised when a job id already exists."""


class HistoricalDownloadJobManager:
    """Manage historical download job lifecycle without executing downloads."""

    def __init__(self, *, queue: InMemoryJobQueue | None = None) -> None:
        self._jobs: Dict[str, HistoricalDownloadJob] = {}
        self._queue = queue or InMemoryJobQueue()
        self._events: list[JobEvent] = []

    @property
    def events(self) -> tuple[JobEvent, ...]:
        """Return immutable snapshot of emitted lifecycle events."""

        return tuple(self._events)

    @property
    def queue(self) -> InMemoryJobQueue:
        """Return the in-memory queue abstraction."""

        return self._queue

    def create_job(
        self,
        *,
        provider: str,
        asset: str,
        timeframe: str,
        start_time: datetime,
        end_time: datetime,
        priority: int = 100,
        job_id: str | None = None,
        created_at: datetime | None = None,
        max_attempts: int = 3,
    ) -> HistoricalDownloadJob:
        """Create a pending immutable job descriptor."""

        new_job = HistoricalDownloadJob(
            job_id=job_id or str(uuid4()),
            provider=provider,
            asset=asset,
            timeframe=timeframe,
            start_time=start_time,
            end_time=end_time,
            priority=priority,
            state=JobState.PENDING,
            created_at=created_at or datetime.now(UTC),
            max_attempts=max_attempts,
        )
        if new_job.job_id in self._jobs:
            raise DuplicateJob(new_job.job_id)
        self._jobs[new_job.job_id] = new_job
        self._events.append(job_created(new_job.job_id, new_job.created_at))
        return new_job

    def get_job(self, job_id: str) -> HistoricalDownloadJob:
        """Return a managed job by id."""

        try:
            return self._jobs[job_id]
        except KeyError as exc:
            raise JobNotFound(job_id) from exc

    def enqueue(self, job_id: str, *, occurred_at: datetime | None = None) -> HistoricalDownloadJob:
        """Move a pending or failed job into the in-memory queue."""

        current = self.get_job(job_id)
        queued = current.transition_to(JobState.QUEUED)
        self._jobs[job_id] = queued
        self._queue.enqueue(queued)
        self._events.append(job_queued(job_id, occurred_at or datetime.now(UTC)))
        return queued

    def dequeue(self, *, occurred_at: datetime | None = None) -> HistoricalDownloadJob | None:
        """Pop the next current queued job and mark it running.

        Queue entries are snapshots. A job may have been cancelled, retried, or
        otherwise transitioned after its snapshot was enqueued. The canonical
        lifecycle state is always the current job stored in ``_jobs``. Stale
        queue entries are skipped and only jobs whose current canonical state is
        exactly ``QUEUED`` may transition to ``RUNNING``.
        """

        while True:
            queued_snapshot = self._queue.dequeue()
            if queued_snapshot is None:
                return None

            current = self._jobs.get(queued_snapshot.job_id)
            if current is None or current.state is not JobState.QUEUED:
                continue

            running = current.transition_to(JobState.RUNNING)
            self._jobs[running.job_id] = running
            self._events.append(job_started(running.job_id, occurred_at or datetime.now(UTC)))
            return running

    def complete(self, job_id: str, *, occurred_at: datetime | None = None) -> HistoricalDownloadJob:
        """Mark a running job as completed."""

        completed = self.get_job(job_id).transition_to(JobState.COMPLETED)
        self._jobs[job_id] = completed
        self._events.append(job_completed(job_id, occurred_at or datetime.now(UTC)))
        return completed

    def fail(self, job_id: str, *, reason: str | None = None, occurred_at: datetime | None = None) -> HistoricalDownloadJob:
        """Mark a running job as failed."""

        failed = self.get_job(job_id).transition_to(JobState.FAILED)
        self._jobs[job_id] = failed
        self._events.append(job_failed(job_id, occurred_at or datetime.now(UTC), reason))
        return failed

    def cancel(self, job_id: str, *, reason: str | None = None, occurred_at: datetime | None = None) -> HistoricalDownloadJob:
        """Cancel a pending, queued, running, or failed job when lifecycle allows it."""

        cancelled = self.get_job(job_id).transition_to(JobState.CANCELLED)
        self._jobs[job_id] = cancelled
        self._events.append(job_cancelled(job_id, occurred_at or datetime.now(UTC), reason))
        return cancelled

    def retry(self, job_id: str, *, occurred_at: datetime | None = None) -> HistoricalDownloadJob:
        """Increment a failed job attempt and re-queue it for a later run."""

        current = self.get_job(job_id)
        if current.state is not JobState.FAILED:
            raise ValueError("only failed jobs can be retried")
        incremented = current.with_attempt_incremented()
        queued = incremented.transition_to(JobState.QUEUED)
        self._jobs[job_id] = queued
        self._queue.enqueue(queued)
        self._events.append(job_queued(job_id, occurred_at or datetime.now(UTC)))
        return queued
