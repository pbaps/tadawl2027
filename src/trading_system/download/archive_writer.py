"""Minimal raw archive writer.

WO-023 executes an already-approved archive write plan through an abstract
storage interface. It intentionally does not implement checksum calculation,
compression, retention, lifecycle management, PostgreSQL loading, bulk
pipelines, retry engines, threading, multiprocessing, or trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .archive_layout import validate_logical_path
from .archive_write_plan import ArchiveWritePlan
from .storage import Storage, StorageError
from .storage_models import StorageWriteReceipt, require_utc


class ArchiveWriteError(RuntimeError):
    """Raised when an archive write cannot be completed."""


class ArchiveWriterEventType(StrEnum):
    """Archive writer event types."""

    ARCHIVE_WRITE_STARTED = "ArchiveWriteStarted"
    ARCHIVE_WRITE_COMPLETED = "ArchiveWriteCompleted"
    ARCHIVE_WRITE_FAILED = "ArchiveWriteFailed"


@dataclass(frozen=True, slots=True)
class ArchiveWriterEvent:
    """Immutable archive writer event record."""

    event_type: ArchiveWriterEventType
    plan_id: str
    artifact_id: str
    occurred_at: datetime
    message: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.plan_id:
            raise ValueError("plan_id is required")
        if not self.artifact_id:
            raise ValueError("artifact_id is required")
        require_utc(self.occurred_at, "occurred_at")
        object.__setattr__(self, "event_type", ArchiveWriterEventType(self.event_type))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class ArchiveWriteResult:
    """Immutable result of executing a planned raw archive write."""

    plan_id: str
    job_id: str
    artifact_id: str
    logical_location: str
    bytes_written: int
    written_at: datetime
    storage_receipt: StorageWriteReceipt
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("plan_id", "job_id", "artifact_id", "logical_location"):
            if not getattr(self, field_name):
                raise ValueError(f"{field_name} is required")
        validate_logical_path(self.logical_location)
        if self.bytes_written < 0:
            raise ValueError("bytes_written must be non-negative")
        require_utc(self.written_at, "written_at")
        if self.storage_receipt.logical_reference != self.logical_location:
            raise ValueError("storage receipt logical reference must match write result")
        if self.storage_receipt.bytes_written != self.bytes_written:
            raise ValueError("storage receipt byte count must match write result")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class ArchiveWriterResult:
    """Immutable outcome wrapper containing result and events."""

    result: ArchiveWriteResult | None
    events: tuple[ArchiveWriterEvent, ...]

    @property
    def is_success(self) -> bool:
        """Return whether the archive write succeeded."""

        return self.result is not None


@dataclass(frozen=True, slots=True)
class RawArchiveWriter:
    """Execute immutable archive write plans through a storage abstraction."""

    storage: Storage
    overwrite_existing: bool = False

    def write(self, plan: ArchiveWritePlan, payload: bytes, *, written_at: datetime | None = None) -> ArchiveWriterResult:
        """Write a planned artifact payload and return immutable metadata.

        The method performs the minimal filesystem operation through the injected
        storage interface only. It does not calculate checksums or manage archive
        lifecycle policies.
        """

        timestamp = written_at or datetime.now(UTC)
        require_utc(timestamp, "written_at")
        started = ArchiveWriterEvent(
            event_type=ArchiveWriterEventType.ARCHIVE_WRITE_STARTED,
            plan_id=plan.plan_id,
            artifact_id=plan.artifact_id,
            occurred_at=timestamp,
            metadata={"logical_reference": plan.planned_artifact.location.logical_reference},
        )
        try:
            result = self._write_payload(plan, payload, timestamp)
        except Exception as exc:
            failed = ArchiveWriterEvent(
                event_type=ArchiveWriterEventType.ARCHIVE_WRITE_FAILED,
                plan_id=plan.plan_id,
                artifact_id=plan.artifact_id,
                occurred_at=datetime.now(UTC),
                message=str(exc),
            )
            return ArchiveWriterResult(result=None, events=(started, failed))
        completed = ArchiveWriterEvent(
            event_type=ArchiveWriterEventType.ARCHIVE_WRITE_COMPLETED,
            plan_id=plan.plan_id,
            artifact_id=plan.artifact_id,
            occurred_at=result.written_at,
            metadata={"bytes_written": result.bytes_written, "logical_location": result.logical_location},
        )
        return ArchiveWriterResult(result=result, events=(started, completed))

    def _write_payload(self, plan: ArchiveWritePlan, payload: bytes, written_at: datetime) -> ArchiveWriteResult:
        location = plan.planned_artifact.location
        logical_directory = location.logical_path
        logical_reference = location.logical_reference
        validate_logical_path(logical_directory)
        validate_logical_path(logical_reference)
        try:
            if self.storage.exists(logical_reference) and not self.overwrite_existing:
                raise ArchiveWriteError(f"planned artifact already exists: {logical_reference}")
            self.storage.create_directory(logical_directory)
            receipt = self.storage.write_bytes(logical_reference, payload, overwrite=self.overwrite_existing)
        except StorageError as exc:
            raise ArchiveWriteError(str(exc)) from exc
        return ArchiveWriteResult(
            plan_id=plan.plan_id,
            job_id=plan.job_id,
            artifact_id=plan.artifact_id,
            logical_location=logical_reference,
            bytes_written=len(payload),
            written_at=written_at,
            storage_receipt=receipt,
            metadata={
                "provider": plan.provider,
                "planned_format": plan.planned_artifact.planned_format.value,
                "checksum_algorithm": plan.planned_artifact.planned_checksum_algorithm.value,
            },
        )
