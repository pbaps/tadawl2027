"""Immutable database load execution events."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .session_models import require_utc


class LoadExecutionEventType(StrEnum):
    """Event types emitted by the executor skeleton."""

    STARTED = "load_execution_started"
    PREPARED = "load_execution_prepared"
    COMPLETED = "load_execution_completed"
    FAILED = "load_execution_failed"


@dataclass(frozen=True, slots=True)
class LoadExecutionEvent:
    """Immutable metadata-only load execution event."""

    event_type: LoadExecutionEventType
    execution_id: str
    plan_id: str
    occurred_at: datetime
    session_id: str | None = None
    connection_id: str | None = None
    message: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.execution_id:
            raise ValueError("execution_id is required")
        if not self.plan_id:
            raise ValueError("plan_id is required")
        require_utc(self.occurred_at, "occurred_at")
        object.__setattr__(self, "event_type", LoadExecutionEventType(self.event_type))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


LoadExecutionStarted = LoadExecutionEvent
LoadExecutionPrepared = LoadExecutionEvent
LoadExecutionCompleted = LoadExecutionEvent
LoadExecutionFailed = LoadExecutionEvent
