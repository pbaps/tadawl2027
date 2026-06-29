from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path

import pytest

from trading_system.download.archive_manifest import ArchiveArtifactType, ArchiveManifest
from trading_system.download.archive_write_events import ArchiveWriteEventType
from trading_system.download.archive_write_plan import PlannedArchiveFormat
from trading_system.download.archive_write_planner import ArchiveWritePlanner
from trading_system.download.checksum import ChecksumAlgorithm, ChecksumValue
from trading_system.providers.base.types import ArtifactKind, ProviderArtifact
from trading_system.providers.dukascopy.parser_models import DukascopyPayloadMetadata, DukascopyRawRecord, ParsedDukascopyResponse


NOW = datetime(2026, 6, 28, 12, 0, tzinfo=UTC)
CHECKSUM = "a" * 64


def provider_artifact(**overrides):
    data = {
        "artifact_id": "artifact-eurusd-1m-20260101",
        "provider_id": "dukascopy",
        "kind": ArtifactKind.RAW_CANDLE_HISTORY,
        "uri": "artifact://dukascopy/EURUSD/1m/2026-01-01",
        "checksum": None,
        "created_at": NOW,
        "metadata": {"format": "json"},
    }
    data.update(overrides)
    return ProviderArtifact(**data)


def parsed_response(**overrides):
    metadata = DukascopyPayloadMetadata(
        provider="dukascopy",
        symbol="EURUSD",
        timeframe="1m",
        response_format="json",
        contract_version="market-data-contract-v1",
        received_at=NOW,
        record_count=1,
    )
    data = {
        "provider": "dukascopy",
        "symbol": "EURUSD",
        "timeframe": "1m",
        "payload_metadata": metadata,
        "raw_records": (DukascopyRawRecord(timestamp_utc=NOW, fields={"open": "1.1"}),),
        "parsed_at": NOW,
    }
    data.update(overrides)
    return ParsedDukascopyResponse(**data)


def manifest(**overrides):
    data = {
        "manifest_id": "manifest-001",
        "job_id": "job-001",
        "provider": "dukascopy",
        "artifact_id": "artifact-eurusd-1m-20260101",
        "artifact_type": ArchiveArtifactType.RAW_CANDLES,
        "logical_path": "archive/dukascopy/EURUSD/1m/year=2026/month=01/raw_candles/artifact-eurusd-1m-20260101",
        "checksum": ChecksumValue(ChecksumAlgorithm.SHA256, CHECKSUM),
        "checksum_algorithm": ChecksumAlgorithm.SHA256,
        "created_at": NOW,
        "contract_version": "market-data-contract-v1",
        "metadata": {"provider_symbol": "EURUSD", "timeframe": "1m"},
    }
    data.update(overrides)
    return ArchiveManifest(**data)


def test_valid_plan_generation():
    result = ArchiveWritePlanner().plan_write(
        provider_artifact=provider_artifact(),
        parsed_response=parsed_response(),
        manifest=manifest(),
        planned_at=NOW,
    )

    assert result.is_success
    assert result.plan is not None
    assert result.plan.provider == "dukascopy"
    assert result.plan.job_id == "job-001"
    assert result.plan.planned_artifact.location.logical_reference.endswith("artifact-eurusd-1m-20260101.json")
    assert result.plan.planned_artifact.planned_format is PlannedArchiveFormat.JSON
    assert result.events[0].event_type is ArchiveWriteEventType.ARCHIVE_WRITE_PLANNED


def test_invalid_manifest_rejection_returns_failed_planning_event():
    result = ArchiveWritePlanner().plan_write(
        provider_artifact=provider_artifact(artifact_id="different-artifact"),
        parsed_response=parsed_response(),
        manifest=manifest(),
        planned_at=NOW,
    )

    assert not result.is_success
    assert result.plan is None
    assert result.events[0].event_type is ArchiveWriteEventType.ARCHIVE_WRITE_PLANNING_FAILED
    assert "artifact id" in result.events[0].message


def test_incompatible_parser_metadata_rejection():
    bad_metadata = DukascopyPayloadMetadata(
        provider="dukascopy",
        symbol="USDJPY",
        timeframe="1m",
        response_format="json",
        contract_version="market-data-contract-v1",
    )
    response = parsed_response(symbol="USDJPY", payload_metadata=bad_metadata)

    result = ArchiveWritePlanner().plan_write(
        provider_artifact=provider_artifact(),
        parsed_response=response,
        manifest=manifest(),
        planned_at=NOW,
    )

    assert not result.is_success
    assert "provider_symbol" in result.events[0].message


def test_contract_version_mismatch_rejection():
    bad_metadata = DukascopyPayloadMetadata(
        provider="dukascopy",
        symbol="EURUSD",
        timeframe="1m",
        response_format="json",
        contract_version="v2",
    )

    result = ArchiveWritePlanner().plan_write(
        provider_artifact=provider_artifact(),
        parsed_response=parsed_response(payload_metadata=bad_metadata),
        manifest=manifest(),
        planned_at=NOW,
    )

    assert not result.is_success
    assert "contract versions" in result.events[0].message


def test_checksum_algorithm_declaration_is_preserved():
    result = ArchiveWritePlanner().plan_write(
        provider_artifact=provider_artifact(),
        parsed_response=parsed_response(),
        manifest=manifest(),
        planned_at=NOW,
    )

    assert result.plan is not None
    assert result.plan.planned_artifact.planned_checksum_algorithm is ChecksumAlgorithm.SHA256


def test_logical_path_validation_rejects_os_paths():
    with pytest.raises(ValueError):
        manifest(logical_path="/tmp/archive/dukascopy")


def test_immutable_plans_and_events():
    result = ArchiveWritePlanner().plan_write(
        provider_artifact=provider_artifact(),
        parsed_response=parsed_response(),
        manifest=manifest(),
        planned_at=NOW,
    )

    with pytest.raises(FrozenInstanceError):
        result.plan.provider = "other"  # type: ignore[union-attr,misc]
    with pytest.raises(FrozenInstanceError):
        result.events[0].message = "mutated"  # type: ignore[misc]


def test_invalid_planned_at_must_be_utc():
    with pytest.raises(ValueError, match="UTC"):
        ArchiveWritePlanner().plan_write(
            provider_artifact=provider_artifact(),
            parsed_response=parsed_response(),
            manifest=manifest(),
            planned_at=datetime(2026, 6, 28, 12, 0),
        )


def test_no_forbidden_runtime_imports_or_io_in_archive_planning_modules():
    module_paths = [
        Path("src/trading_system/download/archive_write_plan.py"),
        Path("src/trading_system/download/archive_write_planner.py"),
        Path("src/trading_system/download/archive_write_events.py"),
    ]
    forbidden = (
        "requests",
        "httpx",
        "aiohttp",
        "psycopg",
        "sqlalchemy.create_engine",
        "open(",
        "Path(",
        "os.makedirs",
        "mkdir(",
        "threading",
        "multiprocessing",
        "to_csv",
        "to_parquet",
    )
    for module_path in module_paths:
        content = module_path.read_text()
        for token in forbidden:
            assert token not in content, f"{token} found in {module_path}"
