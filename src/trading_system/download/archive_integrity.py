"""Provider-independent archive integrity verifier.

The verifier reads an already-written artifact from a configured local storage
root, calculates its SHA-256 checksum, compares it with the manifest, validates
file size and artifact identity, and returns immutable metadata. It does not
load databases, run bulk ingestion, communicate with providers, compress data,
manage retention, schedule work, or execute trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path

from .archive_manifest import ArchiveManifest
from .archive_writer import ArchiveWriteResult
from .checksum import ChecksumAlgorithm, ChecksumValue
from .integrity_events import ArchiveIntegrityEvent, ArchiveIntegrityEventType
from .integrity_models import ArchiveIntegrityResult, ArchiveIntegrityStatus
from .storage_models import validate_logical_reference


class ArchiveIntegrityError(RuntimeError):
    """Raised when archive integrity verification cannot be completed."""


@dataclass(frozen=True, slots=True)
class ArchiveIntegrityOutcome:
    """Immutable wrapper containing integrity result and emitted events."""

    result: ArchiveIntegrityResult
    events: tuple[ArchiveIntegrityEvent, ...]

    @property
    def is_success(self) -> bool:
        """Return whether integrity verification passed."""

        return self.result.status is ArchiveIntegrityStatus.PASSED


@dataclass(frozen=True, slots=True)
class ArchiveIntegrityVerifier:
    """Verify archive artifact integrity using a local storage root.

    The local root is an implementation boundary introduced by WO-024 for
    integrity checks only. Logical references remain abstract and are resolved
    under this root after validation.
    """

    storage_root: Path

    def __post_init__(self) -> None:
        object.__setattr__(self, "storage_root", Path(self.storage_root).resolve())

    def verify(self, write_result: ArchiveWriteResult, manifest: ArchiveManifest) -> ArchiveIntegrityOutcome:
        """Verify a written artifact against its manifest."""

        started_at = datetime.now(UTC)
        started = ArchiveIntegrityEvent(
            event_type=ArchiveIntegrityEventType.ARCHIVE_INTEGRITY_STARTED,
            artifact_id=write_result.artifact_id,
            manifest_id=manifest.manifest_id,
            logical_reference=write_result.logical_location,
            occurred_at=started_at,
        )
        result = self._verify(write_result, manifest)
        event_type = (
            ArchiveIntegrityEventType.ARCHIVE_INTEGRITY_PASSED
            if result.status is ArchiveIntegrityStatus.PASSED
            else ArchiveIntegrityEventType.ARCHIVE_INTEGRITY_FAILED
        )
        completed = ArchiveIntegrityEvent(
            event_type=event_type,
            artifact_id=write_result.artifact_id,
            manifest_id=manifest.manifest_id,
            logical_reference=write_result.logical_location,
            occurred_at=result.verified_at,
            message=result.message,
            metadata={"status": result.status.value},
        )
        return ArchiveIntegrityOutcome(result=result, events=(started, completed))

    def _verify(self, write_result: ArchiveWriteResult, manifest: ArchiveManifest) -> ArchiveIntegrityResult:
        self._validate_identity(write_result, manifest)
        expected_size = write_result.bytes_written
        artifact_path = self._resolve(write_result.logical_location)
        if not artifact_path.exists() or not artifact_path.is_file():
            return self._result(
                write_result,
                manifest,
                status=ArchiveIntegrityStatus.MISSING,
                checksum=None,
                file_size=None,
                expected_size=expected_size,
                message="artifact file is missing",
            )
        data = artifact_path.read_bytes()
        actual_size = len(data)
        checksum = ChecksumValue(algorithm=ChecksumAlgorithm.SHA256, value=sha256(data).hexdigest())
        if actual_size != expected_size:
            return self._result(
                write_result,
                manifest,
                status=ArchiveIntegrityStatus.FAILED,
                checksum=checksum,
                file_size=actual_size,
                expected_size=expected_size,
                message="file size does not match write result",
            )
        if manifest.checksum_algorithm is not ChecksumAlgorithm.SHA256:
            return self._result(
                write_result,
                manifest,
                status=ArchiveIntegrityStatus.FAILED,
                checksum=checksum,
                file_size=actual_size,
                expected_size=expected_size,
                message="WO-024 integrity verification supports SHA-256 manifests only",
            )
        if checksum.value != manifest.checksum.value:
            return self._result(
                write_result,
                manifest,
                status=ArchiveIntegrityStatus.FAILED,
                checksum=checksum,
                file_size=actual_size,
                expected_size=expected_size,
                message="checksum does not match manifest",
            )
        return self._result(
            write_result,
            manifest,
            status=ArchiveIntegrityStatus.PASSED,
            checksum=checksum,
            file_size=actual_size,
            expected_size=expected_size,
            message="archive integrity verification passed",
        )

    def _validate_identity(self, write_result: ArchiveWriteResult, manifest: ArchiveManifest) -> None:
        if write_result.artifact_id != manifest.artifact_id:
            raise ArchiveIntegrityError("write result artifact_id does not match manifest")
        if write_result.job_id != manifest.job_id:
            raise ArchiveIntegrityError("write result job_id does not match manifest")
        if write_result.logical_location != manifest.logical_path:
            raise ArchiveIntegrityError("write result logical location does not match manifest logical path")

    def _result(
        self,
        write_result: ArchiveWriteResult,
        manifest: ArchiveManifest,
        *,
        status: ArchiveIntegrityStatus,
        checksum: ChecksumValue | None,
        file_size: int | None,
        expected_size: int | None,
        message: str,
    ) -> ArchiveIntegrityResult:
        return ArchiveIntegrityResult(
            artifact_id=write_result.artifact_id,
            manifest_id=manifest.manifest_id,
            logical_reference=write_result.logical_location,
            checksum=checksum,
            checksum_algorithm=ChecksumAlgorithm.SHA256,
            file_size_bytes=file_size,
            expected_file_size_bytes=expected_size,
            verified_at=datetime.now(UTC),
            status=status,
            message=message,
            metadata={"provider": manifest.provider, "contract_version": manifest.contract_version},
        )

    def _resolve(self, logical_reference: str) -> Path:
        validate_logical_reference(logical_reference)
        candidate = (self.storage_root / Path(*logical_reference.split("/"))).resolve()
        if self.storage_root != candidate and self.storage_root not in candidate.parents:
            raise ArchiveIntegrityError("logical reference resolved outside storage root")
        return candidate
