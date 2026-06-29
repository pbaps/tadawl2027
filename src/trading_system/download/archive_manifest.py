"""Immutable raw archive manifest records.

WO-016 describes future downloaded artifacts only. It does not create files,
create directories, create archives, download data, parse records, contact
providers, or persist data.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .archive_layout import validate_logical_path
from .checksum import ChecksumAlgorithm, ChecksumValue


class ArchiveArtifactType(StrEnum):
    """Provider-neutral artifact categories expected in raw archives."""

    RAW_CANDLES = "raw_candles"
    RAW_TICKS = "raw_ticks"
    PROVIDER_METADATA = "provider_metadata"
    VALIDATION_REPORT = "validation_report"


def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


@dataclass(frozen=True, slots=True)
class ArchiveManifest:
    """Immutable manifest entry for one expected archive artifact."""

    manifest_id: str
    job_id: str
    provider: str
    artifact_id: str
    artifact_type: ArchiveArtifactType
    logical_path: str
    checksum: ChecksumValue
    checksum_algorithm: ChecksumAlgorithm
    created_at: datetime
    contract_version: str
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("manifest_id", "job_id", "provider", "artifact_id", "logical_path", "contract_version"):
            if not getattr(self, field_name):
                raise ValueError(f"{field_name} is required")
        artifact_type = ArchiveArtifactType(self.artifact_type)
        checksum_algorithm = ChecksumAlgorithm(self.checksum_algorithm)
        if self.checksum.algorithm is not checksum_algorithm:
            raise ValueError("checksum_algorithm must match checksum.algorithm")
        validate_logical_path(self.logical_path)
        _require_utc(self.created_at, "created_at")
        object.__setattr__(self, "artifact_type", artifact_type)
        object.__setattr__(self, "checksum_algorithm", checksum_algorithm)
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
