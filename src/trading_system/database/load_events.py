"""Immutable database loader foundation events.

Events are records only. WO-025 does not implement an event bus, database
execution, filesystem IO, provider communication, concurrency, or trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .load_models import require_utc


class LoadEventType(StrEnum):
    """Database loader preparation event types."""

    LOAD_PLANNED = "LoadPlanned"
    LOAD_PREPARED = "LoadPrepared"
    LOAD_PREPARATION_FAILED = "LoadPreparationFailed"


@dataclass(frozen=True, slots=True)
class LoadEvent:
    """Immutable event emitted by load planning or preparation."""

    event_type: LoadEventType
    load_id: str
    plan_id: str
    occurred_at: datetime
    message: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.load_id:
            raise ValueError("load_id is required")
        if not self.plan_id:
            raise ValueError("plan_id is required")
        require_utc(self.occurred_at, "occurred_at")
        object.__setattr__(self, "event_type", LoadEventType(self.event_type))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
