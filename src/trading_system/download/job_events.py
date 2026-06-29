"""Historical download job event types.

Events are immutable records only. WO-013 does not implement an event bus.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping


class JobEventType(StrEnum):
    """Official job lifecycle event names."""

    JOB_CREATED = "JobCreated"
    JOB_QUEUED = "JobQueued"
    JOB_STARTED = "JobStarted"
    JOB_COMPLETED = "JobCompleted"
    JOB_FAILED = "JobFailed"
    JOB_CANCELLED = "JobCancelled"


def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


@dataclass(frozen=True, slots=True)
class JobEvent:
    """Immutable lifecycle event emitted by the in-memory manager API."""

    event_type: JobEventType
    job_id: str
    occurred_at: datetime
    message: str | None = None
    details: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.job_id:
            raise ValueError("job_id is required")
        _require_utc(self.occurred_at, "occurred_at")
        object.__setattr__(self, "event_type", JobEventType(self.event_type))
        object.__setattr__(self, "details", MappingProxyType(dict(self.details)))


def job_created(job_id: str, occurred_at: datetime) -> JobEvent:
    return JobEvent(JobEventType.JOB_CREATED, job_id, occurred_at)


def job_queued(job_id: str, occurred_at: datetime) -> JobEvent:
    return JobEvent(JobEventType.JOB_QUEUED, job_id, occurred_at)


def job_started(job_id: str, occurred_at: datetime) -> JobEvent:
    return JobEvent(JobEventType.JOB_STARTED, job_id, occurred_at)


def job_completed(job_id: str, occurred_at: datetime) -> JobEvent:
    return JobEvent(JobEventType.JOB_COMPLETED, job_id, occurred_at)


def job_failed(job_id: str, occurred_at: datetime, reason: str | None = None) -> JobEvent:
    return JobEvent(JobEventType.JOB_FAILED, job_id, occurred_at, message=reason)


def job_cancelled(job_id: str, occurred_at: datetime, reason: str | None = None) -> JobEvent:
    return JobEvent(JobEventType.JOB_CANCELLED, job_id, occurred_at, message=reason)
