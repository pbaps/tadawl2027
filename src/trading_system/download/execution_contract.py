"""Historical download execution contract objects.

These immutable records define the future handoff between the Historical
Download Orchestrator and provider adapters. They are intentionally data-only:
no download execution, provider communication, file creation, parsing, storage,
threading, multiprocessing, database loading, or trading logic is implemented.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .execution_errors import DownloadExecutionError
from .execution_status import DownloadExecutionStatus


def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


class DownloadArtifactType(StrEnum):
    """Provider-neutral expected artifact types."""

    RAW_CANDLES = "raw_candles"
    RAW_TICKS = "raw_ticks"
    PROVIDER_METADATA = "provider_metadata"
    VALIDATION_REPORT = "validation_report"


class DownloadArtifactFormat(StrEnum):
    """Provider-neutral artifact formats represented as metadata only."""

    CSV = "csv"
    PARQUET = "parquet"
    JSON = "json"
    TEXT = "text"
    BINARY = "binary"


@dataclass(frozen=True, slots=True)
class DownloadExecutionRequest:
    """Immutable request passed to a future provider execution boundary."""

    job_id: str
    provider: str
    asset_id: str
    canonical_symbol: str
    provider_symbol: str
    timeframe: str
    start_time: datetime
    end_time: datetime
    requested_at: datetime
    contract_version: str
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("job_id", "provider", "asset_id", "canonical_symbol", "provider_symbol", "timeframe", "contract_version"):
            if not getattr(self, field_name):
                raise ValueError(f"{field_name} is required")
        _require_utc(self.start_time, "start_time")
        _require_utc(self.end_time, "end_time")
        _require_utc(self.requested_at, "requested_at")
        if self.start_time >= self.end_time:
            raise ValueError("start_time must be earlier than end_time")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class DownloadArtifactMetadata:
    """Immutable metadata record for an expected future output artifact.

    The record may describe a logical path but never creates or writes any file.
    """

    artifact_id: str
    artifact_type: DownloadArtifactType
    format: DownloadArtifactFormat
    logical_path: str
    checksum: str | None
    record_count: int | None
    created_at: datetime
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.artifact_id:
            raise ValueError("artifact_id is required")
        if not self.logical_path:
            raise ValueError("logical_path is required")
        _require_utc(self.created_at, "created_at")
        object.__setattr__(self, "artifact_type", DownloadArtifactType(self.artifact_type))
        object.__setattr__(self, "format", DownloadArtifactFormat(self.format))
        if self.record_count is not None and self.record_count < 0:
            raise ValueError("record_count must be non-negative when provided")
        if self.checksum is not None and not self.checksum.strip():
            raise ValueError("checksum must be non-empty when provided")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class DownloadExecutionResult:
    """Immutable provider-neutral result for a future execution attempt."""

    job_id: str
    provider: str
    status: DownloadExecutionStatus
    started_at: datetime | None = None
    completed_at: datetime | None = None
    artifacts: tuple[DownloadArtifactMetadata, ...] = ()
    error: DownloadExecutionError | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.job_id:
            raise ValueError("job_id is required")
        if not self.provider:
            raise ValueError("provider is required")
        status = DownloadExecutionStatus(self.status)
        object.__setattr__(self, "status", status)
        if self.started_at is not None:
            _require_utc(self.started_at, "started_at")
        if self.completed_at is not None:
            _require_utc(self.completed_at, "completed_at")
        if self.started_at is not None and self.completed_at is not None and self.completed_at < self.started_at:
            raise ValueError("completed_at must not be earlier than started_at")
        artifacts = tuple(self.artifacts)
        object.__setattr__(self, "artifacts", artifacts)
        self._validate_status_consistency(status, artifacts, self.error)
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))

    @staticmethod
    def _validate_status_consistency(
        status: DownloadExecutionStatus,
        artifacts: tuple[DownloadArtifactMetadata, ...],
        error: DownloadExecutionError | None,
    ) -> None:
        if status is DownloadExecutionStatus.SUCCEEDED and error is not None:
            raise ValueError("succeeded results must not include an error")
        if status is DownloadExecutionStatus.FAILED and error is None:
            raise ValueError("failed results require an error")
        if status is DownloadExecutionStatus.NOT_STARTED and artifacts:
            raise ValueError("not_started results must not include artifacts")
        if status is DownloadExecutionStatus.RUNNING and error is not None:
            raise ValueError("running results must not include an error")
