"""Storage abstraction for minimal raw archive writes.

The storage boundary is provider-independent. A simple local filesystem storage
implementation is included for tests and local proof-of-contract only. It does
not implement cloud storage, retention, retries, compression, checksums,
database loading, threading, multiprocessing, or trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol, runtime_checkable

from .archive_layout import validate_logical_path
from .storage_models import StorageWriteReceipt


class StorageError(RuntimeError):
    """Base storage abstraction error."""


class StoragePathError(StorageError):
    """Raised when a logical storage reference is invalid."""


class StorageWriteError(StorageError):
    """Raised when writing a payload fails."""


@runtime_checkable
class Storage(Protocol):
    """Provider-independent storage interface."""

    def write_bytes(self, logical_reference: str, payload: bytes, *, overwrite: bool = False) -> StorageWriteReceipt:
        """Write bytes to a logical artifact reference."""

    def exists(self, logical_reference: str) -> bool:
        """Return whether a logical artifact reference exists."""

    def create_directory(self, logical_directory: str) -> None:
        """Create a logical directory or equivalent storage prefix."""


@dataclass(frozen=True, slots=True)
class LocalFilesystemStorage:
    """Minimal local filesystem storage implementation.

    This implementation maps validated logical references under a configured
    root directory. It is suitable for temporary-directory tests and local
    contract verification only.
    """

    root: Path

    def __post_init__(self) -> None:
        object.__setattr__(self, "root", Path(self.root).resolve())

    def write_bytes(self, logical_reference: str, payload: bytes, *, overwrite: bool = False) -> StorageWriteReceipt:
        target = self._resolve_logical_reference(logical_reference)
        if target.exists() and not overwrite:
            raise StorageWriteError(f"logical artifact already exists: {logical_reference}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
        return StorageWriteReceipt(
            logical_reference=logical_reference,
            bytes_written=len(payload),
            written_at=datetime.now(UTC),
            metadata={"storage_backend": "local_filesystem"},
        )

    def exists(self, logical_reference: str) -> bool:
        return self._resolve_logical_reference(logical_reference).exists()

    def create_directory(self, logical_directory: str) -> None:
        directory = self._resolve_logical_reference(logical_directory)
        directory.mkdir(parents=True, exist_ok=True)

    def _resolve_logical_reference(self, logical_reference: str) -> Path:
        try:
            validate_logical_path(logical_reference)
        except ValueError as exc:
            raise StoragePathError(str(exc)) from exc
        candidate = (self.root / Path(*logical_reference.split("/"))).resolve()
        if self.root != candidate and self.root not in candidate.parents:
            raise StoragePathError("logical reference resolved outside storage root")
        return candidate
