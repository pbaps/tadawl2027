"""Immutable archive integrity verification models.

WO-024 verifies that an already-written archive artifact matches the approved
manifest metadata. It does not load databases, run bulk ingestion, communicate
with providers, compress data, manage retention, schedule work, or execute
trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping

from .checksum import ChecksumAlgorithm, ChecksumValue
from .storage_models import require_utc, validate_logical_reference


class ArchiveIntegrityStatus(StrEnum):
    """Provider-independent integrity verification statuses."""

    PASSED = "passed"
    FAILED = "failed"
    MISSING = "missing"


@dataclass(frozen=True, slots=True)
class ArchiveIntegrityResult:
    """Immutable result of archive integrity verification."""

    artifact_id: str
    manifest_id: str
    logical_reference: str
    checksum: ChecksumValue | None
    checksum_algorithm: ChecksumAlgorithm
    file_size_bytes: int | None
    expected_file_size_bytes: int | None
    verified_at: datetime
    status: ArchiveIntegrityStatus
    message: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("artifact_id", "manifest_id", "logical_reference"):
            if not getattr(self, field_name):
                raise ValueError(f"{field_name} is required")
        validate_logical_reference(self.logical_reference)
        algorithm = ChecksumAlgorithm(self.checksum_algorithm)
        if self.checksum is not None and self.checksum.algorithm is not algorithm:
            raise ValueError("checksum algorithm must match checksum value")
        if self.file_size_bytes is not None and self.file_size_bytes < 0:
            raise ValueError("file_size_bytes must be non-negative")
        if self.expected_file_size_bytes is not None and self.expected_file_size_bytes < 0:
            raise ValueError("expected_file_size_bytes must be non-negative")
        require_utc(self.verified_at, "verified_at")
        object.__setattr__(self, "checksum_algorithm", algorithm)
        object.__setattr__(self, "status", ArchiveIntegrityStatus(self.status))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
