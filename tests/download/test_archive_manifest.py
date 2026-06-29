"""Tests for WO-016 raw archive and artifact manifest metadata layer."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path

import pytest

from trading_system.download.archive_layout import ArchiveLayoutKey, LogicalArchiveLayout, validate_logical_path
from trading_system.download.archive_manifest import ArchiveArtifactType, ArchiveManifest
from trading_system.download.artifact_validator import ArtifactManifestValidator, validate_manifest
from trading_system.download.checksum import ChecksumAlgorithm, ChecksumValue

NOW = datetime(2026, 6, 28, 12, 0, tzinfo=UTC)
PROJECT_ROOT = Path(__file__).resolve().parents[2]
VALID_SHA256 = "a" * 64
VALID_MD5 = "b" * 32


def make_checksum() -> ChecksumValue:
    return ChecksumValue(ChecksumAlgorithm.SHA256, VALID_SHA256)


def make_manifest() -> ArchiveManifest:
    return ArchiveManifest(
        manifest_id="manifest-1",
        job_id="job-1",
        provider="dukascopy",
        artifact_id="artifact-1",
        artifact_type=ArchiveArtifactType.RAW_CANDLES,
        logical_path="archive/dukascopy/EUR_USD/1m/year=2026/month=06/raw_candles/artifact-1",
        checksum=make_checksum(),
        checksum_algorithm=ChecksumAlgorithm.SHA256,
        created_at=NOW,
        contract_version="1.0",
    )


def test_manifest_is_immutable() -> None:
    manifest = make_manifest()

    with pytest.raises(FrozenInstanceError):
        manifest.provider = "mt5"  # type: ignore[misc]


def test_checksum_validation_accepts_sha256_and_legacy_md5() -> None:
    sha = ChecksumValue("sha256", VALID_SHA256)
    legacy = ChecksumValue("md5", VALID_MD5)

    assert sha.reference == f"sha256:{VALID_SHA256}"
    assert legacy.reference == f"md5:{VALID_MD5}"


def test_invalid_checksum_rejection() -> None:
    with pytest.raises(ValueError, match="sha256 checksum"):
        ChecksumValue(ChecksumAlgorithm.SHA256, "abc")

    with pytest.raises(ValueError, match="hexadecimal"):
        ChecksumValue(ChecksumAlgorithm.MD5, "z" * 32)


def test_logical_archive_layout_builds_abstract_relative_path() -> None:
    key = ArchiveLayoutKey(
        provider="yahoo",
        asset_id="AAPL",
        timeframe="1d",
        timestamp=NOW,
        artifact_type="raw_candles",
        artifact_id="artifact-2",
    )
    path = LogicalArchiveLayout().describe(key)

    assert path == "archive/yahoo/AAPL/1d/year=2026/month=06/raw_candles/artifact-2"
    validate_logical_path(path)


def test_logical_path_rejects_os_and_uri_paths() -> None:
    for bad_path in (
        "/archive/yahoo/AAPL",
        "C:/archive/yahoo/AAPL",
        "archive\\yahoo\\AAPL",
        "archive/yahoo/../AAPL",
        "archive//yahoo/AAPL",
        "file://archive/yahoo/AAPL",
    ):
        with pytest.raises(ValueError):
            validate_logical_path(bad_path)


def test_contract_version_validation() -> None:
    manifest = make_manifest()
    validator = ArtifactManifestValidator(expected_contract_version="1.0")

    assert validator.validate(manifest).is_valid is True
    mismatch = validate_manifest(manifest, expected_contract_version="2.0")
    assert mismatch.is_valid is False
    assert "contract version mismatch" in mismatch.errors


def test_artifact_metadata_validation() -> None:
    manifest = make_manifest()
    result = validate_manifest(manifest, expected_contract_version="1.0")

    assert result.is_valid is True
    assert result.errors == ()

    with pytest.raises(ValueError, match="checksum_algorithm"):
        ArchiveManifest(
            manifest_id="manifest-2",
            job_id="job-1",
            provider="dukascopy",
            artifact_id="artifact-2",
            artifact_type=ArchiveArtifactType.RAW_CANDLES,
            logical_path="archive/dukascopy/EUR_USD/1m/year=2026/month=06/raw_candles/artifact-2",
            checksum=make_checksum(),
            checksum_algorithm=ChecksumAlgorithm.MD5,
            created_at=NOW,
            contract_version="1.0",
        )


def test_utc_timestamp_enforcement() -> None:
    with pytest.raises(ValueError, match="created_at must be timezone-aware UTC"):
        ArchiveManifest(
            manifest_id="manifest-3",
            job_id="job-1",
            provider="dukascopy",
            artifact_id="artifact-3",
            artifact_type=ArchiveArtifactType.RAW_CANDLES,
            logical_path="archive/dukascopy/EUR_USD/1m/year=2026/month=06/raw_candles/artifact-3",
            checksum=make_checksum(),
            checksum_algorithm=ChecksumAlgorithm.SHA256,
            created_at=datetime(2026, 6, 28, 12, 0),
            contract_version="1.0",
        )


def test_no_filesystem_io_occurs_when_describing_manifest(tmp_path: Path) -> None:
    before = set(tmp_path.iterdir())
    manifest = make_manifest()
    validator = ArtifactManifestValidator(expected_contract_version="1.0")
    assert validator.validate(manifest).is_valid
    after = set(tmp_path.iterdir())

    assert after == before


def test_archive_manifest_sources_contain_no_forbidden_integrations() -> None:
    forbidden = (
        "import requests",
        "from requests",
        "import httpx",
        "from httpx",
        "import aiohttp",
        "from aiohttp",
        "import MetaTrader5",
        "import yfinance",
        "import yahooquery",
        "import psycopg",
        "import psycopg2",
        "import threading",
        "import multiprocessing",
        "pandas.read_csv",
        "pyarrow",
        "sqlalchemy.create_engine",
        "Path(",
        "builtins.open",
        "write_text",
        "write_bytes",
        "mkdir",
    )
    files = [
        PROJECT_ROOT / "src" / "trading_system" / "download" / "archive_manifest.py",
        PROJECT_ROOT / "src" / "trading_system" / "download" / "archive_layout.py",
        PROJECT_ROOT / "src" / "trading_system" / "download" / "checksum.py",
        PROJECT_ROOT / "src" / "trading_system" / "download" / "artifact_validator.py",
    ]
    combined = "\n".join(path.read_text(encoding="utf-8") for path in files)

    for token in forbidden:
        assert token not in combined, f"Forbidden token {token!r} found in archive manifest sources"
