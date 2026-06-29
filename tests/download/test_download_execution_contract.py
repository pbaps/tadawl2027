"""Tests for WO-015 historical download execution contract objects."""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from trading_system.download.execution_contract import (
    DownloadArtifactFormat,
    DownloadArtifactMetadata,
    DownloadArtifactType,
    DownloadExecutionRequest,
    DownloadExecutionResult,
)
from trading_system.download.execution_errors import DownloadExecutionError, ProviderErrorCategory
from trading_system.download.execution_status import DownloadExecutionStatus

NOW = datetime(2026, 6, 28, 12, 0, tzinfo=UTC)
START = datetime(2026, 1, 1, tzinfo=UTC)
END = datetime(2026, 1, 2, tzinfo=UTC)
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def make_request() -> DownloadExecutionRequest:
    return DownloadExecutionRequest(
        job_id="job-1",
        provider="dukascopy",
        asset_id="EUR_USD",
        canonical_symbol="EUR/USD",
        provider_symbol="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        requested_at=NOW,
        contract_version="1.0",
    )


def make_artifact() -> DownloadArtifactMetadata:
    return DownloadArtifactMetadata(
        artifact_id="artifact-1",
        artifact_type=DownloadArtifactType.RAW_CANDLES,
        format=DownloadArtifactFormat.CSV,
        logical_path="raw/dukascopy/EUR_USD/1m/2026-01-01.csv",
        checksum="sha256:abc123",
        record_count=1440,
        created_at=NOW,
    )


def make_error() -> DownloadExecutionError:
    return DownloadExecutionError(
        error_code="RATE_LIMIT",
        message="provider rate limit",
        retryable=True,
        provider_error_category=ProviderErrorCategory.RATE_LIMIT,
        occurred_at=NOW,
    )


def test_execution_request_is_immutable() -> None:
    request = make_request()

    with pytest.raises(FrozenInstanceError):
        request.provider = "mt5"  # type: ignore[misc]


def test_execution_result_is_immutable() -> None:
    result = DownloadExecutionResult(
        job_id="job-1",
        provider="dukascopy",
        status=DownloadExecutionStatus.SUCCEEDED,
        started_at=NOW,
        completed_at=NOW + timedelta(minutes=1),
        artifacts=(make_artifact(),),
    )

    with pytest.raises(FrozenInstanceError):
        result.status = DownloadExecutionStatus.FAILED  # type: ignore[misc]


def test_utc_timestamp_enforcement_for_request() -> None:
    with pytest.raises(ValueError, match="start_time must be timezone-aware UTC"):
        DownloadExecutionRequest(
            job_id="job-1",
            provider="dukascopy",
            asset_id="EUR_USD",
            canonical_symbol="EUR/USD",
            provider_symbol="EURUSD",
            timeframe="1m",
            start_time=datetime(2026, 1, 1),
            end_time=END,
            requested_at=NOW,
            contract_version="1.0",
        )


def test_invalid_date_range_is_rejected() -> None:
    with pytest.raises(ValueError, match="start_time must be earlier"):
        DownloadExecutionRequest(
            job_id="job-1",
            provider="dukascopy",
            asset_id="EUR_USD",
            canonical_symbol="EUR/USD",
            provider_symbol="EURUSD",
            timeframe="1m",
            start_time=END,
            end_time=START,
            requested_at=NOW,
            contract_version="1.0",
        )


def test_status_values_are_official() -> None:
    assert {status.value for status in DownloadExecutionStatus} == {
        "not_started",
        "running",
        "succeeded",
        "failed",
        "cancelled",
        "partial",
    }


def test_artifact_metadata_validation() -> None:
    artifact = make_artifact()

    assert artifact.artifact_type is DownloadArtifactType.RAW_CANDLES
    assert artifact.format is DownloadArtifactFormat.CSV
    assert artifact.record_count == 1440

    with pytest.raises(ValueError, match="record_count"):
        DownloadArtifactMetadata(
            artifact_id="artifact-2",
            artifact_type=DownloadArtifactType.RAW_CANDLES,
            format=DownloadArtifactFormat.CSV,
            logical_path="raw/example.csv",
            checksum=None,
            record_count=-1,
            created_at=NOW,
        )


def test_error_representation_validation() -> None:
    error = make_error()

    assert error.retryable is True
    assert error.provider_error_category is ProviderErrorCategory.RATE_LIMIT

    with pytest.raises(ValueError, match="occurred_at must be timezone-aware UTC"):
        DownloadExecutionError(
            error_code="X",
            message="bad timestamp",
            retryable=False,
            provider_error_category=ProviderErrorCategory.UNKNOWN,
            occurred_at=datetime(2026, 1, 1),
        )


def test_result_timing_consistency() -> None:
    with pytest.raises(ValueError, match="completed_at"):
        DownloadExecutionResult(
            job_id="job-1",
            provider="dukascopy",
            status=DownloadExecutionStatus.SUCCEEDED,
            started_at=NOW,
            completed_at=NOW - timedelta(seconds=1),
            artifacts=(make_artifact(),),
        )


def test_failed_results_require_error_and_succeeded_results_reject_error() -> None:
    with pytest.raises(ValueError, match="failed results require"):
        DownloadExecutionResult(job_id="job-1", provider="dukascopy", status=DownloadExecutionStatus.FAILED)

    with pytest.raises(ValueError, match="succeeded results"):
        DownloadExecutionResult(
            job_id="job-1",
            provider="dukascopy",
            status=DownloadExecutionStatus.SUCCEEDED,
            error=make_error(),
        )


def test_no_filesystem_write_occurs_when_creating_contract_objects(tmp_path: Path) -> None:
    before = set(tmp_path.iterdir())
    DownloadExecutionResult(
        job_id="job-1",
        provider="dukascopy",
        status=DownloadExecutionStatus.SUCCEEDED,
        started_at=NOW,
        completed_at=NOW + timedelta(seconds=1),
        artifacts=(
            DownloadArtifactMetadata(
                artifact_id="artifact-3",
                artifact_type=DownloadArtifactType.RAW_CANDLES,
                format=DownloadArtifactFormat.CSV,
                logical_path=str(tmp_path / "future.csv"),
                checksum=None,
                record_count=0,
                created_at=NOW,
            ),
        ),
    )
    after = set(tmp_path.iterdir())

    assert after == before


def test_download_execution_contract_source_contains_no_forbidden_integrations() -> None:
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
        "builtins.open",
        "Path.write_text",
        "Path.write_bytes",
    )
    files = [
        PROJECT_ROOT / "src" / "trading_system" / "download" / "execution_contract.py",
        PROJECT_ROOT / "src" / "trading_system" / "download" / "execution_errors.py",
        PROJECT_ROOT / "src" / "trading_system" / "download" / "execution_status.py",
    ]
    combined = "\n".join(path.read_text(encoding="utf-8") for path in files)

    for token in forbidden:
        assert token not in combined, f"Forbidden token {token!r} found in execution contract sources"
