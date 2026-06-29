"""Provider-independent historical download worker skeleton.

The worker accepts a DownloadExecutionRequest and manages lifecycle-only
metadata. It intentionally does not execute provider calls, perform downloads,
read or write files, parse CSV/Parquet, connect to PostgreSQL, spawn threads or
processes, or run trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Any, Mapping

from .execution_contract import DownloadExecutionRequest, DownloadExecutionResult
from .execution_errors import DownloadExecutionError, ProviderErrorCategory
from .execution_status import DownloadExecutionStatus
from .worker_events import (
    WorkerEvent,
    worker_assigned,
    worker_cancelled,
    worker_completed,
    worker_failed,
    worker_started,
)
from .worker_state import WorkerState, validate_worker_transition


def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


@dataclass(frozen=True, slots=True)
class DownloadExecutionContext:
    """Immutable execution context for a single worker assignment."""

    worker_id: str
    job_id: str
    provider: str
    execution_request: DownloadExecutionRequest
    assigned_at: datetime
    state: WorkerState
    metadata: Mapping[str, Any] = None

    def __post_init__(self) -> None:
        if not self.worker_id:
            raise ValueError("worker_id is required")
        if not self.job_id:
            raise ValueError("job_id is required")
        if not self.provider:
            raise ValueError("provider is required")
        if self.execution_request.job_id != self.job_id:
            raise ValueError("execution_request job_id must match context job_id")
        if self.execution_request.provider != self.provider:
            raise ValueError("execution_request provider must match context provider")
        _require_utc(self.assigned_at, "assigned_at")
        object.__setattr__(self, "state", WorkerState(self.state))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata or {})))

    def transition_to(self, target: WorkerState) -> "DownloadExecutionContext":
        """Return a new context with the target worker state."""

        target_state = WorkerState(target)
        validate_worker_transition(self.state, target_state)
        return replace(self, state=target_state)


class HistoricalDownloadWorker:
    """Lifecycle-only worker skeleton for future historical download execution."""

    def __init__(self, worker_id: str) -> None:
        if not worker_id:
            raise ValueError("worker_id is required")
        self.worker_id = worker_id
        self._context: DownloadExecutionContext | None = None
        self._events: list[WorkerEvent] = []

    @property
    def state(self) -> WorkerState:
        """Return the current worker state."""

        if self._context is None:
            return WorkerState.IDLE
        return self._context.state

    @property
    def context(self) -> DownloadExecutionContext | None:
        """Return the current immutable execution context, if assigned."""

        return self._context

    @property
    def events(self) -> tuple[WorkerEvent, ...]:
        """Return immutable event snapshot."""

        return tuple(self._events)

    def assign(self, request: DownloadExecutionRequest, *, assigned_at: datetime | None = None) -> DownloadExecutionContext:
        """Assign a request to an idle worker without executing it."""

        if self._context is not None and self._context.state not in {WorkerState.COMPLETED, WorkerState.FAILED, WorkerState.CANCELLED}:
            raise ValueError("worker already has an active assignment")
        now = assigned_at or datetime.now(UTC)
        _require_utc(now, "assigned_at")
        context = DownloadExecutionContext(
            worker_id=self.worker_id,
            job_id=request.job_id,
            provider=request.provider,
            execution_request=request,
            assigned_at=now,
            state=WorkerState.ASSIGNED,
        )
        self._context = context
        self._events.append(worker_assigned(self.worker_id, request.job_id, now))
        return context

    def prepare(self, *, occurred_at: datetime | None = None) -> DownloadExecutionContext:
        """Move an assigned worker into preparing state."""

        return self._transition(WorkerState.PREPARING, occurred_at=occurred_at)

    def start(self, *, occurred_at: datetime | None = None) -> DownloadExecutionContext:
        """Move a prepared worker into executing state without provider calls."""

        context = self._transition(WorkerState.EXECUTING, occurred_at=occurred_at)
        event_time = occurred_at or datetime.now(UTC)
        self._events.append(worker_started(self.worker_id, context.job_id, event_time))
        return context

    def complete(self, *, completed_at: datetime | None = None) -> DownloadExecutionResult:
        """Complete lifecycle and return a success result without artifacts."""

        if self._context is None:
            raise ValueError("worker has no assigned execution context")
        now = completed_at or datetime.now(UTC)
        _require_utc(now, "completed_at")
        current = self._context
        completed_context = current.transition_to(WorkerState.COMPLETED)
        self._context = completed_context
        self._events.append(worker_completed(self.worker_id, completed_context.job_id, now))
        return DownloadExecutionResult(
            job_id=completed_context.job_id,
            provider=completed_context.provider,
            status=DownloadExecutionStatus.SUCCEEDED,
            started_at=current.assigned_at,
            completed_at=now,
            artifacts=(),
        )

    def fail(self, *, reason: str, failed_at: datetime | None = None) -> DownloadExecutionResult:
        """Fail lifecycle and return a provider-neutral failure result."""

        if not reason:
            raise ValueError("reason is required")
        if self._context is None:
            raise ValueError("worker has no assigned execution context")
        now = failed_at or datetime.now(UTC)
        _require_utc(now, "failed_at")
        failed_context = self._context.transition_to(WorkerState.FAILED)
        self._context = failed_context
        self._events.append(worker_failed(self.worker_id, failed_context.job_id, now, reason))
        return DownloadExecutionResult(
            job_id=failed_context.job_id,
            provider=failed_context.provider,
            status=DownloadExecutionStatus.FAILED,
            started_at=failed_context.assigned_at,
            completed_at=now,
            error=DownloadExecutionError(
                error_code="WORKER_FAILED",
                message=reason,
                retryable=False,
                provider_error_category=ProviderErrorCategory.UNKNOWN,
                occurred_at=now,
            ),
        )

    def cancel(self, *, reason: str | None = None, cancelled_at: datetime | None = None) -> DownloadExecutionResult:
        """Cancel lifecycle and return a cancelled result."""

        if self._context is None:
            raise ValueError("worker has no assigned execution context")
        now = cancelled_at or datetime.now(UTC)
        _require_utc(now, "cancelled_at")
        cancelled_context = self._context.transition_to(WorkerState.CANCELLED)
        self._context = cancelled_context
        self._events.append(worker_cancelled(self.worker_id, cancelled_context.job_id, now, reason))
        return DownloadExecutionResult(
            job_id=cancelled_context.job_id,
            provider=cancelled_context.provider,
            status=DownloadExecutionStatus.CANCELLED,
            started_at=cancelled_context.assigned_at,
            completed_at=now,
        )

    def initialize_execution_context(self, request: DownloadExecutionRequest, *, assigned_at: datetime | None = None) -> DownloadExecutionContext:
        """Alias for assign used by architecture wording."""

        return self.assign(request, assigned_at=assigned_at)

    def produce_not_started_result(self, request: DownloadExecutionRequest) -> DownloadExecutionResult:
        """Produce a not-started result object without side effects."""

        return DownloadExecutionResult(job_id=request.job_id, provider=request.provider, status=DownloadExecutionStatus.NOT_STARTED)

    def _transition(self, target: WorkerState, *, occurred_at: datetime | None = None) -> DownloadExecutionContext:
        if self._context is None:
            raise ValueError("worker has no assigned execution context")
        if occurred_at is not None:
            _require_utc(occurred_at, "occurred_at")
        transitioned = self._context.transition_to(target)
        self._context = transitioned
        return transitioned
