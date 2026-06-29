"""Immutable events emitted by the provider execution bridge.

The bridge emits local event records only. It does not implement an event bus,
network communication, downloads, filesystem IO, parsing, database loading, or
trading logic.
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


class BridgeEventType(StrEnum):
    """Provider-neutral execution bridge event types."""

    EXECUTION_STARTED = "bridge_execution_started"
    EXECUTION_COMPLETED = "bridge_execution_completed"
    EXECUTION_FAILED = "bridge_execution_failed"
    PROVIDER_NOT_IMPLEMENTED = "provider_not_implemented"


@dataclass(frozen=True, slots=True)
class BridgeEvent:
    """Immutable event snapshot for a single bridge execution step."""

    event_type: BridgeEventType
    job_id: str
    provider: str
    occurred_at: datetime
    message: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.job_id:
            raise ValueError("job_id is required")
        if not self.provider:
            raise ValueError("provider is required")
        _require_utc(self.occurred_at, "occurred_at")
        object.__setattr__(self, "event_type", BridgeEventType(self.event_type))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


def bridge_execution_started(job_id: str, provider: str, occurred_at: datetime) -> BridgeEvent:
    """Create a bridge execution started event."""

    return BridgeEvent(BridgeEventType.EXECUTION_STARTED, job_id, provider, occurred_at)


def bridge_execution_completed(job_id: str, provider: str, occurred_at: datetime) -> BridgeEvent:
    """Create a bridge execution completed event."""

    return BridgeEvent(BridgeEventType.EXECUTION_COMPLETED, job_id, provider, occurred_at)


def bridge_execution_failed(job_id: str, provider: str, occurred_at: datetime, message: str) -> BridgeEvent:
    """Create a bridge execution failed event."""

    return BridgeEvent(BridgeEventType.EXECUTION_FAILED, job_id, provider, occurred_at, message=message)


def provider_not_implemented(job_id: str, provider: str, occurred_at: datetime, message: str) -> BridgeEvent:
    """Create a provider not implemented event."""

    return BridgeEvent(BridgeEventType.PROVIDER_NOT_IMPLEMENTED, job_id, provider, occurred_at, message=message)
