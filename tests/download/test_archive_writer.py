from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path

import pytest

from trading_system.download.archive_write_plan import (
    ArchiveWritePlan,
    PlannedArchiveFormat,
    PlannedArchiveLocation,
    PlannedArtifact,
)
from trading_system.download.archive_writer import (
    ArchiveWriteError,
    ArchiveWriterEventType,
    ArchiveWriterResult,
    RawArchiveWriter,
)
from trading_system.download.checksum import ChecksumAlgorithm
from trading_system.download.storage import LocalFilesystemStorage, StoragePathError, StorageWriteError
from trading_system.download.storage_models import StorageWriteReceipt


def utc_now() -> datetime:
    return datetime(2026, 6, 28, 12, 0, tzinfo=UTC)


def make_plan(*, logical_path: str = "archive/dukascopy/EURUSD/1m/year=2026/month=06/raw_candles/artifact-1") -> ArchiveWritePlan:
    location = PlannedArchiveLocation(logical_path=logical_path, logical_filename="artifact-1.json")
    artifact = PlannedArtifact(
        artifact_id="artifact-1",
        artifact_type="raw_candles",
        location=location,
        planned_format=PlannedArchiveFormat.JSON,
        planned_checksum_algorithm=ChecksumAlgorithm.SHA256,
        metadata={"source": "test"},
    )
    return ArchiveWritePlan(
        plan_id="plan-1",
        job_id="job-1",
        provider="dukascopy",
        artifact_id="artifact-1",
        manifest_id="manifest-1",
        parsed_symbol="EURUSD",
        timeframe="1m",
        planned_artifact=artifact,
        created_at=utc_now(),
        contract_version="market-data-contract-v1",
    )


def test_archive_writer_write_succeeds(tmp_path: Path) -> None:
    writer = RawArchiveWriter(storage=LocalFilesystemStorage(tmp_path))
    plan = make_plan()

    outcome = writer.write(plan, b'{"records": []}', written_at=utc_now())

    assert outcome.is_success
    assert outcome.result is not None
    assert outcome.result.bytes_written == 15
    assert outcome.result.logical_location.endswith("artifact-1.json")
    assert (tmp_path / "archive" / "dukascopy" / "EURUSD" / "1m" / "year=2026" / "month=06" / "raw_candles" / "artifact-1" / "artifact-1.json").read_bytes() == b'{"records": []}'
    assert [event.event_type for event in outcome.events] == [
        ArchiveWriterEventType.ARCHIVE_WRITE_STARTED,
        ArchiveWriterEventType.ARCHIVE_WRITE_COMPLETED,
    ]


def test_archive_writer_creates_required_directories(tmp_path: Path) -> None:
    writer = RawArchiveWriter(storage=LocalFilesystemStorage(tmp_path))
    plan = make_plan()

    writer.write(plan, b"payload", written_at=utc_now())

    assert (tmp_path / "archive" / "dukascopy" / "EURUSD" / "1m" / "year=2026" / "month=06" / "raw_candles" / "artifact-1").is_dir()


def test_archive_writer_rejects_overwrite_by_default(tmp_path: Path) -> None:
    writer = RawArchiveWriter(storage=LocalFilesystemStorage(tmp_path))
    plan = make_plan()

    first = writer.write(plan, b"first", written_at=utc_now())
    second = writer.write(plan, b"second", written_at=utc_now())

    assert first.is_success
    assert not second.is_success
    assert second.result is None
    assert second.events[-1].event_type is ArchiveWriterEventType.ARCHIVE_WRITE_FAILED


def test_archive_writer_allows_overwrite_when_configured(tmp_path: Path) -> None:
    writer = RawArchiveWriter(storage=LocalFilesystemStorage(tmp_path), overwrite_existing=True)
    plan = make_plan()

    first = writer.write(plan, b"first", written_at=utc_now())
    second = writer.write(plan, b"second", written_at=utc_now())

    assert first.is_success
    assert second.is_success
    assert second.result is not None
    assert second.result.bytes_written == 6


def test_local_storage_rejects_invalid_paths(tmp_path: Path) -> None:
    storage = LocalFilesystemStorage(tmp_path)

    with pytest.raises(StoragePathError):
        storage.exists("../escape")

    with pytest.raises(StoragePathError):
        storage.create_directory("C:/not/logical")


def test_writer_reports_storage_failures(tmp_path: Path) -> None:
    class FailingStorage:
        def exists(self, logical_reference: str) -> bool:
            return False

        def create_directory(self, logical_directory: str) -> None:
            raise StorageWriteError("boom")

        def write_bytes(self, logical_reference: str, payload: bytes, *, overwrite: bool = False) -> StorageWriteReceipt:
            raise AssertionError("write_bytes should not be called after create_directory failure")

    writer = RawArchiveWriter(storage=FailingStorage())

    outcome = writer.write(make_plan(), b"payload", written_at=utc_now())

    assert isinstance(outcome, ArchiveWriterResult)
    assert not outcome.is_success
    assert outcome.events[-1].event_type is ArchiveWriterEventType.ARCHIVE_WRITE_FAILED
    assert "boom" in (outcome.events[-1].message or "")


def test_write_result_is_immutable(tmp_path: Path) -> None:
    writer = RawArchiveWriter(storage=LocalFilesystemStorage(tmp_path))
    outcome = writer.write(make_plan(), b"payload", written_at=utc_now())

    assert outcome.result is not None
    with pytest.raises(FrozenInstanceError):
        outcome.result.bytes_written = 0  # type: ignore[misc]


def test_events_are_immutable(tmp_path: Path) -> None:
    writer = RawArchiveWriter(storage=LocalFilesystemStorage(tmp_path))
    outcome = writer.write(make_plan(), b"payload", written_at=utc_now())

    with pytest.raises(FrozenInstanceError):
        outcome.events[0].message = "changed"  # type: ignore[misc]


def test_storage_receipt_validates_utc() -> None:
    with pytest.raises(ValueError, match="written_at must be timezone-aware UTC"):
        StorageWriteReceipt(logical_reference="archive/a", bytes_written=1, written_at=datetime(2026, 6, 28))


def test_no_forbidden_runtime_imports_in_archive_writer() -> None:
    source_files = [
        Path("src/trading_system/download/archive_writer.py"),
        Path("src/trading_system/download/storage.py"),
        Path("src/trading_system/download/storage_models.py"),
    ]
    forbidden = (
        "requests",
        "httpx",
        "aiohttp",
        "psycopg",
        "sqlalchemy",
        "threading",
        "multiprocessing",
        "subprocess",
        "MetaTrader5",
        "yfinance",
        "yahooquery",
    )
    for path in source_files:
        import_lines = "\n".join(
            line for line in path.read_text(encoding="utf-8").splitlines()
            if line.startswith("import ") or line.startswith("from ")
        )
        for token in forbidden:
            assert token not in import_lines


def test_writer_does_not_calculate_checksum_or_compress() -> None:
    text = Path("src/trading_system/download/archive_writer.py").read_text(encoding="utf-8")
    forbidden = ("hashlib", "gzip", "zipfile", "tarfile")
    for token in forbidden:
        assert token not in text
