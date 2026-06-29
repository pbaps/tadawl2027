from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from hashlib import sha256

import pytest

from trading_system.download.archive_integrity import ArchiveIntegrityError, ArchiveIntegrityVerifier
from trading_system.download.archive_manifest import ArchiveArtifactType, ArchiveManifest
from trading_system.download.archive_writer import ArchiveWriteResult
from trading_system.download.checksum import ChecksumAlgorithm, ChecksumValue
from trading_system.download.integrity_events import ArchiveIntegrityEventType
from trading_system.download.integrity_models import ArchiveIntegrityStatus
from trading_system.download.storage_models import StorageWriteReceipt


def utc_now() -> datetime:
    return datetime.now(UTC)


def make_write_result(logical_reference: str, payload: bytes) -> ArchiveWriteResult:
    receipt = StorageWriteReceipt(
        logical_reference=logical_reference,
        bytes_written=len(payload),
        written_at=utc_now(),
    )
    return ArchiveWriteResult(
        plan_id="plan-1",
        job_id="job-1",
        artifact_id="artifact-1",
        logical_location=logical_reference,
        bytes_written=len(payload),
        written_at=utc_now(),
        storage_receipt=receipt,
    )


def make_manifest(logical_reference: str, payload: bytes) -> ArchiveManifest:
    return ArchiveManifest(
        manifest_id="manifest-1",
        job_id="job-1",
        provider="dukascopy",
        artifact_id="artifact-1",
        artifact_type=ArchiveArtifactType.RAW_CANDLES,
        logical_path=logical_reference,
        checksum=ChecksumValue(ChecksumAlgorithm.SHA256, sha256(payload).hexdigest()),
        checksum_algorithm=ChecksumAlgorithm.SHA256,
        created_at=utc_now(),
        contract_version="1.0",
    )


def write_payload(root, logical_reference: str, payload: bytes) -> None:
    path = root.joinpath(*logical_reference.split("/"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)


def test_successful_archive_integrity_verification(tmp_path) -> None:
    payload = b"canonical archive payload"
    logical_reference = "raw/dukascopy/EURUSD/1m/2026/06/payload.bin"
    write_payload(tmp_path, logical_reference, payload)
    verifier = ArchiveIntegrityVerifier(tmp_path)

    outcome = verifier.verify(make_write_result(logical_reference, payload), make_manifest(logical_reference, payload))

    assert outcome.is_success
    assert outcome.result.status is ArchiveIntegrityStatus.PASSED
    assert outcome.result.checksum.value == sha256(payload).hexdigest()
    assert outcome.result.file_size_bytes == len(payload)
    assert [event.event_type for event in outcome.events] == [
        ArchiveIntegrityEventType.ARCHIVE_INTEGRITY_STARTED,
        ArchiveIntegrityEventType.ARCHIVE_INTEGRITY_PASSED,
    ]


def test_checksum_mismatch_fails(tmp_path) -> None:
    payload = b"actual payload"
    manifest_payload = b"different payload"
    logical_reference = "raw/dukascopy/EURUSD/1m/2026/06/payload.bin"
    write_payload(tmp_path, logical_reference, payload)
    verifier = ArchiveIntegrityVerifier(tmp_path)

    outcome = verifier.verify(make_write_result(logical_reference, payload), make_manifest(logical_reference, manifest_payload))

    assert not outcome.is_success
    assert outcome.result.status is ArchiveIntegrityStatus.FAILED
    assert outcome.result.message == "checksum does not match manifest"
    assert outcome.events[-1].event_type is ArchiveIntegrityEventType.ARCHIVE_INTEGRITY_FAILED


def test_file_size_mismatch_fails(tmp_path) -> None:
    payload = b"actual payload"
    logical_reference = "raw/dukascopy/EURUSD/1m/2026/06/payload.bin"
    write_payload(tmp_path, logical_reference, payload + b" extra")
    verifier = ArchiveIntegrityVerifier(tmp_path)

    outcome = verifier.verify(make_write_result(logical_reference, payload), make_manifest(logical_reference, payload + b" extra"))

    assert outcome.result.status is ArchiveIntegrityStatus.FAILED
    assert outcome.result.message == "file size does not match write result"
    assert outcome.result.file_size_bytes == len(payload + b" extra")
    assert outcome.result.expected_file_size_bytes == len(payload)


def test_missing_file_returns_missing_status(tmp_path) -> None:
    payload = b"missing payload"
    logical_reference = "raw/dukascopy/EURUSD/1m/2026/06/missing.bin"
    verifier = ArchiveIntegrityVerifier(tmp_path)

    outcome = verifier.verify(make_write_result(logical_reference, payload), make_manifest(logical_reference, payload))

    assert outcome.result.status is ArchiveIntegrityStatus.MISSING
    assert outcome.result.message == "artifact file is missing"
    assert outcome.events[-1].event_type is ArchiveIntegrityEventType.ARCHIVE_INTEGRITY_FAILED


def test_identity_mismatch_raises_before_verification(tmp_path) -> None:
    payload = b"payload"
    logical_reference = "raw/dukascopy/EURUSD/1m/2026/06/payload.bin"
    manifest = make_manifest(logical_reference, payload)
    mismatched = ArchiveWriteResult(
        plan_id="plan-1",
        job_id="job-2",
        artifact_id="artifact-1",
        logical_location=logical_reference,
        bytes_written=len(payload),
        written_at=utc_now(),
        storage_receipt=StorageWriteReceipt(
            logical_reference=logical_reference,
            bytes_written=len(payload),
            written_at=utc_now(),
        ),
    )

    with pytest.raises(ArchiveIntegrityError, match="job_id"):
        ArchiveIntegrityVerifier(tmp_path).verify(mismatched, manifest)


def test_integrity_results_and_events_are_immutable(tmp_path) -> None:
    payload = b"immutable"
    logical_reference = "raw/dukascopy/EURUSD/1m/2026/06/immutable.bin"
    write_payload(tmp_path, logical_reference, payload)
    outcome = ArchiveIntegrityVerifier(tmp_path).verify(
        make_write_result(logical_reference, payload),
        make_manifest(logical_reference, payload),
    )

    with pytest.raises(FrozenInstanceError):
        outcome.result.status = ArchiveIntegrityStatus.FAILED  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        outcome.events[0].message = "changed"  # type: ignore[misc]


def test_no_forbidden_runtime_integrations_in_integrity_modules() -> None:
    import inspect
    import trading_system.download.archive_integrity as archive_integrity
    import trading_system.download.integrity_models as integrity_models
    import trading_system.download.integrity_events as integrity_events

    source = "\n".join(
        inspect.getsource(module) for module in (archive_integrity, integrity_models, integrity_events)
    )
    forbidden = [
        "requests",
        "httpx",
        "aiohttp",
        "psycopg",
        "sqlalchemy.create_engine",
        "threading",
        "multiprocessing",
        "copy_expert",
        "upssert",
        "trading_signal",
    ]
    for token in forbidden:
        assert token not in source
