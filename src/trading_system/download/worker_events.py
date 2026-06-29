"""Historical download worker event records.

Events are immutable records only. WO-017 does not implement an event bus.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping


def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


class WorkerEventType(StrEnum):
    """Official worker lifecycle event names."""

    WORKER_ASSIGNED = "WorkerAssigned"
    WORKER_STARTED = "WorkerStarted"
    WORKER_COMPLETED = "WorkerCompleted"
    WORKER_FAILED = "WorkerFailed"
    WORKER_CANCELLED = "WorkerCancelled"


@dataclass(frozen=True, slots=True)
class WorkerEvent:
    """Immutable worker lifecycle event."""

    event_type: WorkerEventType
    worker_id: str
    job_id: str
    occurred_at: datetime
    message: str | None = None
    details: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.worker_id:
            raise ValueError("worker_id is required")
        if not self.job_id:
            raise ValueError("job_id is required")
        _require_utc(self.occurred_at, "occurred_at")
        object.__setattr__(self, "event_type", WorkerEventType(self.event_type))
        object.__setattr__(self, "details", MappingProxyType(dict(self.details)))


def worker_assigned(worker_id: str, job_id: str, occurred_at: datetime) -> WorkerEvent:
    return WorkerEvent(WorkerEventType.WORKER_ASSIGNED, worker_id, job_id, occurred_at)


def worker_started(worker_id: str, job_id: str, occurred_at: datetime) -> WorkerEvent:
    return WorkerEvent(WorkerEventType.WORKER_STARTED, worker_id, job_id, occurred_at)


def worker_completed(worker_id: str, job_id: str, occurred_at: datetime) -> WorkerEvent:
    return WorkerEvent(WorkerEventType.WORKER_COMPLETED, worker_id, job_id, occurred_at)


def worker_failed(worker_id: str, job_id: str, occurred_at: datetime, reason: str | None = None) -> WorkerEvent:
    return WorkerEvent(WorkerEventType.WORKER_FAILED, worker_id, job_id, occurred_at, message=reason)


def worker_cancelled(worker_id: str, job_id: str, occurred_at: datetime, reason: str | None = None) -> WorkerEvent:
    return WorkerEvent(WorkerEventType.WORKER_CANCELLED, worker_id, job_id, occurred_at, message=reason)
