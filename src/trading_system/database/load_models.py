"""Immutable database loader foundation models.

The models describe future load preparation only. They do not execute database
statements, open connections, manage transactions, touch files, communicate with
providers, start workers, or implement trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping


class LoadStatus(StrEnum):
    """Provider-independent load preparation statuses."""

    PLANNED = "planned"
    PREPARED = "prepared"
    FAILED = "failed"


class LoadValidationRequirement(StrEnum):
    """Validation gates that a future loader implementation must satisfy."""

    CONTRACT_VERSION = "contract_version"
    INTEGRITY_PASSED = "integrity_passed"
    TARGET_ALLOWED = "target_allowed"
    RECORD_COUNT_AVAILABLE = "record_count_available"
    UTC_TIMESTAMPS = "utc_timestamps"


class LoadStrategy(StrEnum):
    """Abstract future loading strategies.

    The names are planning labels only. WO-025 deliberately avoids statement
    generation or execution.
    """

    METADATA_ONLY = "metadata_only"
    VALIDATED_BATCH = "validated_batch"
    FUTURE_BULK = "future_bulk"


def require_utc(value: datetime, field_name: str) -> None:
    """Validate that a datetime is timezone-aware UTC."""

    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


@dataclass(frozen=True, slots=True)
class LoadPreparationResult:
    """Immutable result produced by the loader preparation boundary."""

    load_id: str
    plan_id: str
    status: LoadStatus
    prepared_at: datetime
    message: str | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.load_id:
            raise ValueError("load_id is required")
        if not self.plan_id:
            raise ValueError("plan_id is required")
        require_utc(self.prepared_at, "prepared_at")
        object.__setattr__(self, "status", LoadStatus(self.status))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
