"""In-memory historical download job queue abstraction."""

from __future__ import annotations

from dataclasses import dataclass, field
from heapq import heappop, heappush
from itertools import count

from .job import HistoricalDownloadJob
from .job_state import JobState


@dataclass(slots=True)
class InMemoryJobQueue:
    """Deterministic priority queue for queued jobs.

    Lower numeric priority values are dequeued first. Jobs with equal priority
    retain enqueue order. The queue has no scheduling, workers, timers, or
    concurrency features.
    """

    _items: list[tuple[int, int, HistoricalDownloadJob]] = field(default_factory=list)
    _sequence: object = field(default_factory=count)

    def enqueue(self, job: HistoricalDownloadJob) -> None:
        """Add a queued job to the in-memory queue."""

        if job.state is not JobState.QUEUED:
            raise ValueError("only queued jobs can be enqueued")
        heappush(self._items, (job.priority, next(self._sequence), job))

    def dequeue(self) -> HistoricalDownloadJob | None:
        """Return the next queued job, or None when the queue is empty."""

        if not self._items:
            return None
        return heappop(self._items)[2]

    def __len__(self) -> int:
        return len(self._items)

    def is_empty(self) -> bool:
        """Return whether the queue currently has no jobs."""

        return not self._items
