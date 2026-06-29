"""Historical download worker lifecycle state machine.

WO-017 implements a provider-independent worker skeleton only. The worker state
machine manages execution lifecycle metadata and does not call providers,
download, parse, write files, use databases, spawn threads, or run trading logic.
"""

from __future__ import annotations

from enum import StrEnum


class WorkerState(StrEnum):
    """Provider-independent worker states."""

    IDLE = "idle"
    ASSIGNED = "assigned"
    PREPARING = "preparing"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


TERMINAL_WORKER_STATES = frozenset({WorkerState.COMPLETED, WorkerState.FAILED, WorkerState.CANCELLED})

LEGAL_WORKER_TRANSITIONS: dict[WorkerState, frozenset[WorkerState]] = {
    WorkerState.IDLE: frozenset({WorkerState.ASSIGNED}),
    WorkerState.ASSIGNED: frozenset({WorkerState.PREPARING, WorkerState.CANCELLED}),
    WorkerState.PREPARING: frozenset({WorkerState.EXECUTING, WorkerState.FAILED, WorkerState.CANCELLED}),
    WorkerState.EXECUTING: frozenset({WorkerState.COMPLETED, WorkerState.FAILED, WorkerState.CANCELLED}),
    WorkerState.COMPLETED: frozenset(),
    WorkerState.FAILED: frozenset(),
    WorkerState.CANCELLED: frozenset(),
}


class InvalidWorkerStateTransition(ValueError):
    """Raised when a worker lifecycle transition is not legal."""


def validate_worker_transition(current: WorkerState, target: WorkerState) -> None:
    """Validate a worker lifecycle transition."""

    current_state = WorkerState(current)
    target_state = WorkerState(target)
    if target_state not in LEGAL_WORKER_TRANSITIONS[current_state]:
        raise InvalidWorkerStateTransition(f"cannot transition worker from {current_state.value} to {target_state.value}")
