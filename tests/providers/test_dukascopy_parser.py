"""WO-021 tests for the Dukascopy response parser contract."""

from __future__ import annotations

import json
from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path

import pytest

from trading_system.providers.dukascopy.parser import DukascopyResponseParser
from trading_system.providers.dukascopy.parser_errors import (
    InvalidDukascopyPayloadError,
    MalformedDukascopyResponseError,
    MissingDukascopyFieldError,
    UnsupportedDukascopyFormatError,
)
from trading_system.providers.dukascopy.parser_models import DukascopyRawRecord

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def sample_payload() -> dict[str, object]:
    return {
        "format": "dukascopy_minimal_json_v1",
        "provider": "dukascopy",
        "symbol": "EURUSD",
        "timeframe": "1m",
        "metadata": {
            "contract_version": "market-data-contract-v1.0",
            "source_request_url": "dukascopy://request/EURUSD/1m/2026-01-01",
            "content_type": "application/json",
            "record_count": 2,
            "received_at": "2026-01-01T00:02:00Z",
            "payload_scope": "static-test-sample",
        },
        "records": [
            {
                "timestamp_utc": "2026-01-01T00:00:00Z",
                "open": 1.1,
                "high": 1.2,
                "low": 1.0,
                "close": 1.15,
                "volume": None,
            },
            {
                "timestamp_utc": "2026-01-01T00:01:00+00:00",
                "open": 1.15,
                "high": 1.25,
                "low": 1.14,
                "close": 1.2,
                "volume": None,
            },
        ],
    }


def test_valid_mapping_payload_parses_successfully() -> None:
    parsed = DukascopyResponseParser().parse(sample_payload())

    assert parsed.provider == "dukascopy"
    assert parsed.symbol == "EURUSD"
    assert parsed.timeframe == "1m"
    assert parsed.payload_metadata.response_format == "dukascopy_minimal_json_v1"
    assert parsed.payload_metadata.extra["payload_scope"] == "static-test-sample"
    assert len(parsed.raw_records) == 2
    assert parsed.raw_records[0].timestamp_utc == datetime(2026, 1, 1, 0, 0, tzinfo=UTC)
    assert parsed.raw_records[0].fields["open"] == 1.1
    assert parsed.parsed_at.tzinfo is UTC


def test_valid_json_bytes_payload_parses_successfully() -> None:
    payload = json.dumps(sample_payload()).encode("utf-8")

    parsed = DukascopyResponseParser().parse(payload)

    assert parsed.provider == "dukascopy"
    assert parsed.payload_metadata.record_count == 2


def test_malformed_json_payload_fails() -> None:
    with pytest.raises(MalformedDukascopyResponseError):
        DukascopyResponseParser().parse(b"{not-json")


def test_non_mapping_payload_fails() -> None:
    with pytest.raises(InvalidDukascopyPayloadError):
        DukascopyResponseParser().parse(["not", "a", "mapping"])  # type: ignore[arg-type]


def test_missing_payload_field_fails() -> None:
    payload = sample_payload()
    del payload["metadata"]

    with pytest.raises(MissingDukascopyFieldError):
        DukascopyResponseParser().parse(payload)


def test_missing_record_field_fails() -> None:
    payload = sample_payload()
    records = payload["records"]
    assert isinstance(records, list)
    del records[0]["close"]

    with pytest.raises(MissingDukascopyFieldError):
        DukascopyResponseParser().parse(payload)


def test_unsupported_format_fails() -> None:
    payload = sample_payload()
    payload["format"] = "unexpected"

    with pytest.raises(UnsupportedDukascopyFormatError):
        DukascopyResponseParser().parse(payload)


def test_provider_mismatch_fails() -> None:
    payload = sample_payload()
    payload["provider"] = "other"

    with pytest.raises(InvalidDukascopyPayloadError):
        DukascopyResponseParser().parse(payload)


def test_record_count_mismatch_fails() -> None:
    payload = sample_payload()
    metadata = payload["metadata"]
    assert isinstance(metadata, dict)
    metadata["record_count"] = 99

    with pytest.raises(MalformedDukascopyResponseError):
        DukascopyResponseParser().parse(payload)


def test_non_utc_or_unsorted_timestamps_fail() -> None:
    non_utc_payload = sample_payload()
    records = non_utc_payload["records"]
    assert isinstance(records, list)
    records[0]["timestamp_utc"] = "2026-01-01T00:00:00"
    with pytest.raises(MalformedDukascopyResponseError):
        DukascopyResponseParser().parse(non_utc_payload)

    unsorted_payload = sample_payload()
    records = unsorted_payload["records"]
    assert isinstance(records, list)
    records[1]["timestamp_utc"] = "2025-12-31T23:59:00Z"
    with pytest.raises(MalformedDukascopyResponseError):
        DukascopyResponseParser().parse(unsorted_payload)


def test_parser_models_are_immutable() -> None:
    parsed = DukascopyResponseParser().parse(sample_payload())

    with pytest.raises(FrozenInstanceError):
        parsed.symbol = "GBPUSD"  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        parsed.raw_records[0].timestamp_utc = datetime.now(UTC)  # type: ignore[misc]
    with pytest.raises(TypeError):
        parsed.raw_records[0].fields["open"] = 9.9  # type: ignore[index]


def test_raw_record_requires_utc() -> None:
    with pytest.raises(ValueError):
        DukascopyRawRecord(timestamp_utc=datetime(2026, 1, 1), fields={})


def test_source_request_url_must_not_contain_secrets() -> None:
    payload = sample_payload()
    metadata = payload["metadata"]
    assert isinstance(metadata, dict)
    metadata["source_request_url"] = "dukascopy://request/EURUSD?api_key=secret"

    with pytest.raises(MalformedDukascopyResponseError):
        DukascopyResponseParser().parse(payload)


def test_no_forbidden_runtime_tokens_in_parser_modules() -> None:
    forbidden_tokens = {
        "import requests",
        "from requests",
        "import httpx",
        "from httpx",
        "import aiohttp",
        "from aiohttp",
        "urllib.request",
        "socket",
        "Path(",
        "open(",
        ".write(",
        "pandas",
        "pyarrow",
        "parquet",
        "sqlalchemy.create_engine",
        "psycopg",
        "COPY ",
        "UPSERT",
        "MetaTrader5",
        "yfinance",
        "trading_signal",
    }
    for path in (PROJECT_ROOT / "src" / "trading_system" / "providers" / "dukascopy").glob("parser*.py"):
        text = path.read_text(encoding="utf-8")
        for token in forbidden_tokens:
            assert token not in text, f"Forbidden token {token!r} found in {path}"
