"""Database load execution coordination models.

WO-028 records lifecycle metadata for preparing a database load. The models are
immutable and do not run statements, persist ORM objects, touch files,
communicate with providers, or implement trading behavior.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .session_models import require_utc


class LoadExecutionState(StrEnum):
    """Lifecycle states for load execution preparation."""

    CREATED = "created"
    STARTED = "started"
    PREPARED = "prepared"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class LoadExecutionMetadata:
    """Immutable metadata for a load execution attempt."""

    execution_id: str
    plan_id: str
    state: LoadExecutionState
    created_at: datetime
    started_at: datetime | None = None
    prepared_at: datetime | None = None
    completed_at: datetime | None = None
    failed_at: datetime | None = None
    session_id: str | None = None
    connection_id: str | None = None
    outcome: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.execution_id:
            raise ValueError("execution_id is required")
        if not self.plan_id:
            raise ValueError("plan_id is required")
        require_utc(self.created_at, "created_at")
        last = self.created_at
        for field_name in ("started_at", "prepared_at", "completed_at", "failed_at"):
            value = getattr(self, field_name)
            if value is not None:
                require_utc(value, field_name)
                if value < last:
                    raise ValueError(f"{field_name} must follow lifecycle ordering")
                last = value
        state = LoadExecutionState(self.state)
        if state is LoadExecutionState.COMPLETED and self.completed_at is None:
            raise ValueError("completed executions require completed_at")
        if state is LoadExecutionState.FAILED and self.failed_at is None:
            raise ValueError("failed executions require failed_at")
        object.__setattr__(self, "state", state)
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class LoadExecutionResult:
    """Immutable result produced by the executor skeleton."""

    execution_id: str
    plan_id: str
    state: LoadExecutionState
    session_id: str | None
    connection_id: str | None
    started_at: datetime
    completed_at: datetime | None = None
    failed_at: datetime | None = None
    outcome: str | None = None
    message: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.execution_id:
            raise ValueError("execution_id is required")
        if not self.plan_id:
            raise ValueError("plan_id is required")
        require_utc(self.started_at, "started_at")
        if self.completed_at is not None:
            require_utc(self.completed_at, "completed_at")
            if self.completed_at < self.started_at:
                raise ValueError("completed_at must not precede started_at")
        if self.failed_at is not None:
            require_utc(self.failed_at, "failed_at")
            if self.failed_at < self.started_at:
                raise ValueError("failed_at must not precede started_at")
        state = LoadExecutionState(self.state)
        if state is LoadExecutionState.COMPLETED and self.completed_at is None:
            raise ValueError("completed result requires completed_at")
        if state is LoadExecutionState.FAILED and self.failed_at is None:
            raise ValueError("failed result requires failed_at")
        object.__setattr__(self, "state", state)
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
