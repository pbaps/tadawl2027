"""Immutable archive write planning records.

WO-022 plans future archive writes only. These objects describe logical archive
operations without creating resources, calculating checksums,
performing provider communication, parsing records, loading databases, or
executing trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .archive_layout import validate_logical_path
from .checksum import ChecksumAlgorithm


class PlannedArchiveFormat(StrEnum):
    """Logical formats allowed for future raw archive artifacts."""

    JSON = "json"
    CSV = "csv"
    BINARY = "binary"
    PARQUET = "parquet"


def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


def _validate_logical_filename(value: str) -> None:
    if not value:
        raise ValueError("logical_filename is required")
    if "/" in value or "\\" in value:
        raise ValueError("logical_filename must not contain path separators")
    validate_logical_path(value)


@dataclass(frozen=True, slots=True)
class PlannedArchiveLocation:
    """Logical archive location for a future artifact.

    The location is an abstract archive reference, not an operating-system path.
    """

    logical_path: str
    logical_filename: str

    def __post_init__(self) -> None:
        validate_logical_path(self.logical_path)
        _validate_logical_filename(self.logical_filename)

    @property
    def logical_reference(self) -> str:
        """Return the abstract archive reference without touching a filesystem."""

        reference = f"{self.logical_path}/{self.logical_filename}"
        validate_logical_path(reference)
        return reference


@dataclass(frozen=True, slots=True)
class PlannedArtifact:
    """Metadata-only description of one future archive artifact."""

    artifact_id: str
    artifact_type: str
    location: PlannedArchiveLocation
    planned_format: PlannedArchiveFormat
    planned_checksum_algorithm: ChecksumAlgorithm
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("artifact_id", "artifact_type"):
            if not getattr(self, field_name):
                raise ValueError(f"{field_name} is required")
        object.__setattr__(self, "planned_format", PlannedArchiveFormat(self.planned_format))
        object.__setattr__(self, "planned_checksum_algorithm", ChecksumAlgorithm(self.planned_checksum_algorithm))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class ArchiveWritePlan:
    """Immutable metadata-only plan for a future archive write."""

    plan_id: str
    job_id: str
    provider: str
    artifact_id: str
    manifest_id: str
    parsed_symbol: str
    timeframe: str
    planned_artifact: PlannedArtifact
    created_at: datetime
    contract_version: str
    planned_metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in (
            "plan_id",
            "job_id",
            "provider",
            "artifact_id",
            "manifest_id",
            "parsed_symbol",
            "timeframe",
            "contract_version",
        ):
            if not getattr(self, field_name):
                raise ValueError(f"{field_name} is required")
        _require_utc(self.created_at, "created_at")
        if self.planned_artifact.artifact_id != self.artifact_id:
            raise ValueError("planned artifact id must match plan artifact_id")
        object.__setattr__(self, "planned_metadata", MappingProxyType(dict(self.planned_metadata)))
