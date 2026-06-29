"""Database load contract records.

WO-025 defines immutable inputs for a future database loading boundary. The
contract is metadata-only and performs no database execution, filesystem IO,
provider communication, concurrency, or trading activity.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType
from typing import Any, Mapping

from .load_models import require_utc


@dataclass(frozen=True, slots=True)
class LoadContractVersion:
    """Immutable database load contract version identifier."""

    value: str

    def __post_init__(self) -> None:
        if not self.value:
            raise ValueError("contract version is required")
        if not self.value.startswith("db-load-contract-v"):
            raise ValueError("contract version must start with db-load-contract-v")


@dataclass(frozen=True, slots=True)
class LoadSource:
    """Immutable reference to an integrity-verified archive artifact."""

    artifact_id: str
    manifest_id: str
    logical_reference: str
    integrity_status: str
    record_count: int | None = None
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("artifact_id", "manifest_id", "logical_reference", "integrity_status"):
            if not getattr(self, field_name):
                raise ValueError(f"{field_name} is required")
        if self.integrity_status != "passed":
            raise ValueError("load source requires passed integrity status")
        if self.record_count is not None and self.record_count < 0:
            raise ValueError("record_count must be non-negative")
        if ".." in self.logical_reference or self.logical_reference.startswith(("/", "\\")):
            raise ValueError("logical_reference must remain logical and relative")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class LoadTarget:
    """Immutable logical target for future database loading."""

    schema_name: str
    table_name: str
    logical_domain: str
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for field_name in ("schema_name", "table_name", "logical_domain"):
            value = getattr(self, field_name)
            if not value:
                raise ValueError(f"{field_name} is required")
            if not value.replace("_", "").isalnum():
                raise ValueError(f"{field_name} must be an identifier-like value")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))

    @property
    def logical_name(self) -> str:
        """Return a logical schema/table name without generating statements."""

        return f"{self.schema_name}.{self.table_name}"


@dataclass(frozen=True, slots=True)
class LoadMetadata:
    """Immutable audit metadata for a load request."""

    requested_by: str
    requested_at: datetime
    contract_version: LoadContractVersion
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.requested_by:
            raise ValueError("requested_by is required")
        require_utc(self.requested_at, "requested_at")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class LoadRequest:
    """Immutable request to prepare a future load operation."""

    load_id: str
    source: LoadSource
    target: LoadTarget
    metadata: LoadMetadata

    def __post_init__(self) -> None:
        if not self.load_id:
            raise ValueError("load_id is required")
