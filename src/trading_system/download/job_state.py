"""Historical download job lifecycle states.

WO-013 implements only lifecycle state validation. It does not execute provider
operations, perform I/O, or persist jobs.
"""

from __future__ import annotations

from enum import StrEnum


class JobState(StrEnum):
    """Official provider-independent historical download job states."""

    PENDING = "pending"
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


TERMINAL_STATES = frozenset({JobState.COMPLETED, JobState.FAILED, JobState.CANCELLED})

LEGAL_TRANSITIONS: dict[JobState, frozenset[JobState]] = {
    JobState.PENDING: frozenset({JobState.QUEUED, JobState.CANCELLED}),
    JobState.QUEUED: frozenset({JobState.RUNNING, JobState.CANCELLED}),
    JobState.RUNNING: frozenset({JobState.COMPLETED, JobState.FAILED, JobState.CANCELLED}),
    JobState.COMPLETED: frozenset(),
    JobState.FAILED: frozenset({JobState.QUEUED, JobState.CANCELLED}),
    JobState.CANCELLED: frozenset(),
}


class InvalidJobStateTransition(ValueError):
    """Raised when a job lifecycle transition is not legal."""


def validate_transition(current: JobState, target: JobState) -> None:
    """Raise when moving from current to target is not allowed."""

    if target not in LEGAL_TRANSITIONS[current]:
        raise InvalidJobStateTransition(f"cannot transition job from {current.value} to {target.value}")
