"""Immutable events emitted by the historical download orchestrator.

The events are in-memory records only. This module does not implement an event
bus, storage layer, provider communication, parsing, or execution workers.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping


def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


class OrchestratorEventType(StrEnum):
    """Supported historical orchestration event types."""

    PROVIDER_SELECTED = "ProviderSelected"
    PROVIDER_REJECTED = "ProviderRejected"
    JOB_ASSIGNED = "JobAssigned"
    ORCHESTRATION_COMPLETED = "OrchestrationCompleted"


@dataclass(frozen=True, slots=True)
class OrchestratorEvent:
    """Provider-independent immutable orchestration event."""

    event_type: OrchestratorEventType
    job_id: str
    occurred_at: datetime
    provider_id: str | None = None
    reason: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.job_id:
            raise ValueError("job_id is required")
        _require_utc(self.occurred_at, "occurred_at")
        object.__setattr__(self, "event_type", OrchestratorEventType(self.event_type))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


def provider_selected(job_id: str, provider_id: str, occurred_at: datetime, *, reason: str | None = None) -> OrchestratorEvent:
    """Create a ProviderSelected event."""

    return OrchestratorEvent(
        event_type=OrchestratorEventType.PROVIDER_SELECTED,
        job_id=job_id,
        provider_id=provider_id,
        occurred_at=occurred_at,
        reason=reason,
    )


def provider_rejected(job_id: str, provider_id: str, occurred_at: datetime, *, reason: str) -> OrchestratorEvent:
    """Create a ProviderRejected event."""

    return OrchestratorEvent(
        event_type=OrchestratorEventType.PROVIDER_REJECTED,
        job_id=job_id,
        provider_id=provider_id,
        occurred_at=occurred_at,
        reason=reason,
    )


def job_assigned(job_id: str, provider_id: str, occurred_at: datetime, *, metadata: Mapping[str, Any] | None = None) -> OrchestratorEvent:
    """Create a JobAssigned event."""

    return OrchestratorEvent(
        event_type=OrchestratorEventType.JOB_ASSIGNED,
        job_id=job_id,
        provider_id=provider_id,
        occurred_at=occurred_at,
        metadata=metadata or {},
    )


def orchestration_completed(job_id: str, provider_id: str | None, occurred_at: datetime, *, reason: str | None = None) -> OrchestratorEvent:
    """Create an OrchestrationCompleted event."""

    return OrchestratorEvent(
        event_type=OrchestratorEventType.ORCHESTRATION_COMPLETED,
        job_id=job_id,
        provider_id=provider_id,
        occurred_at=occurred_at,
        reason=reason,
    )
