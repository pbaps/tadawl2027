"""Immutable historical download job model."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from types import MappingProxyType
from typing import Any, Mapping

from .job_state import JobState, validate_transition


def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


@dataclass(frozen=True, slots=True)
class HistoricalDownloadJob:
    """Provider-independent job descriptor.

    The job describes a requested historical data range. It deliberately stores
    orchestration data only and has no knowledge of provider clients, storage,
    parsing, or database loading.
    """

    job_id: str
    provider: str
    asset: str
    timeframe: str
    start_time: datetime
    end_time: datetime
    priority: int
    state: JobState
    created_at: datetime
    attempt: int = 0
    max_attempts: int = 3
    metadata: Mapping[str, Any] | None = None

    def __post_init__(self) -> None:
        if not self.job_id:
            raise ValueError("job_id is required")
        if not self.provider:
            raise ValueError("provider is required")
        if not self.asset:
            raise ValueError("asset is required")
        if not self.timeframe:
            raise ValueError("timeframe is required")
        _require_utc(self.start_time, "start_time")
        _require_utc(self.end_time, "end_time")
        _require_utc(self.created_at, "created_at")
        if self.start_time >= self.end_time:
            raise ValueError("start_time must be earlier than end_time")
        if self.attempt < 0:
            raise ValueError("attempt must be non-negative")
        if self.max_attempts < 1:
            raise ValueError("max_attempts must be at least 1")
        object.__setattr__(self, "state", JobState(self.state))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata or {})))

    def transition_to(self, target: JobState) -> "HistoricalDownloadJob":
        """Return a new job with target state after validating the lifecycle."""

        target_state = JobState(target)
        validate_transition(self.state, target_state)
        return replace(self, state=target_state)

    def with_attempt_incremented(self) -> "HistoricalDownloadJob":
        """Return a new job with one additional retry attempt."""

        if self.attempt + 1 > self.max_attempts:
            raise ValueError("job retry attempts exhausted")
        return replace(self, attempt=self.attempt + 1)
