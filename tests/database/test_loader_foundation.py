from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import UTC, datetime
from pathlib import Path

import pytest

from trading_system.database import (
    DatabaseLoader,
    LoadContractVersion,
    LoadEvent,
    LoadEventType,
    LoadMetadata,
    LoadPlan,
    LoadPlanError,
    LoadPreparationResult,
    LoadRequest,
    LoadSource,
    LoadStatus,
    LoadTarget,
    LoadValidationRequirement,
)
from trading_system.database.load_models import LoadStrategy


NOW = datetime(2026, 6, 29, 8, 0, tzinfo=UTC)


def source(**overrides):
    data = {
        "artifact_id": "artifact-1",
        "manifest_id": "manifest-1",
        "logical_reference": "raw/dukascopy/EURUSD/1m/2026/06/artifact.bin",
        "integrity_status": "passed",
        "record_count": 3,
    }
    data.update(overrides)
    return LoadSource(**data)


def target(**overrides):
    data = {
        "schema_name": "market_raw",
        "table_name": "raw_candle",
        "logical_domain": "historical_raw_market_data",
    }
    data.update(overrides)
    return LoadTarget(**data)


def metadata(**overrides):
    data = {
        "requested_by": "wo-025-test",
        "requested_at": NOW,
        "contract_version": LoadContractVersion("db-load-contract-v1"),
    }
    data.update(overrides)
    return LoadMetadata(**data)


def request(**overrides):
    data = {
        "load_id": "load-1",
        "source": source(),
        "target": target(),
        "metadata": metadata(),
    }
    data.update(overrides)
    return LoadRequest(**data)


def plan(**overrides):
    req = overrides.pop("load_request", request())
    data = {
        "plan_id": "plan-1",
        "load_request": req,
        "source": req.source,
        "destination": req.target,
        "strategy": LoadStrategy.VALIDATED_BATCH,
        "expected_record_count": 3,
        "validation_requirements": (
            LoadValidationRequirement.CONTRACT_VERSION,
            LoadValidationRequirement.INTEGRITY_PASSED,
            LoadValidationRequirement.TARGET_ALLOWED,
        ),
        "planned_at": NOW,
    }
    data.update(overrides)
    return LoadPlan(**data)


def test_load_contract_objects_are_immutable() -> None:
    load_request = request()
    with pytest.raises(FrozenInstanceError):
        load_request.load_id = "changed"  # type: ignore[misc]
    with pytest.raises(TypeError):
        load_request.metadata.metadata["x"] = "y"  # type: ignore[index]


def test_load_plan_is_immutable_and_normalizes_enums() -> None:
    load_plan = plan(strategy="metadata_only")
    assert load_plan.strategy is LoadStrategy.METADATA_ONLY
    assert LoadValidationRequirement.INTEGRITY_PASSED in load_plan.validation_requirements
    with pytest.raises(FrozenInstanceError):
        load_plan.plan_id = "changed"  # type: ignore[misc]


def test_load_events_are_immutable() -> None:
    event = LoadEvent(
        event_type=LoadEventType.LOAD_PLANNED,
        load_id="load-1",
        plan_id="plan-1",
        occurred_at=NOW,
        metadata={"stage": "planned"},
    )
    with pytest.raises(FrozenInstanceError):
        event.message = "changed"  # type: ignore[misc]
    with pytest.raises(TypeError):
        event.metadata["stage"] = "changed"  # type: ignore[index]


def test_contract_version_validation() -> None:
    with pytest.raises(ValueError):
        LoadContractVersion("v1")


def test_utc_timestamp_validation() -> None:
    naive = datetime(2026, 6, 29, 8, 0)
    with pytest.raises(ValueError):
        LoadMetadata(
            requested_by="tester",
            requested_at=naive,
            contract_version=LoadContractVersion("db-load-contract-v1"),
        )


def test_invalid_source_rejected() -> None:
    with pytest.raises(ValueError):
        source(integrity_status="failed")
    with pytest.raises(ValueError):
        source(logical_reference="/absolute/path")


def test_invalid_destination_rejected() -> None:
    with pytest.raises(ValueError):
        target(schema_name="market-raw")


def test_load_plan_validation_rejects_mismatched_source() -> None:
    req = request()
    with pytest.raises(LoadPlanError):
        plan(load_request=req, source=source(artifact_id="artifact-2"))


def test_load_plan_requires_integrity_validation() -> None:
    req = request()
    with pytest.raises(LoadPlanError):
        plan(load_request=req, validation_requirements=(LoadValidationRequirement.CONTRACT_VERSION,))


def test_database_loader_prepares_valid_plan_without_execution() -> None:
    loader = DatabaseLoader(loader_id="loader-foundation")
    result, events = loader.prepare_load_execution(plan())
    assert isinstance(result, LoadPreparationResult)
    assert result.status is LoadStatus.PREPARED
    assert [event.event_type for event in events] == [LoadEventType.LOAD_PLANNED, LoadEventType.LOAD_PREPARED]


def test_database_loader_returns_failed_result_for_invalid_plan_metadata() -> None:
    req = request(source=source(record_count=2))
    load_plan = plan(load_request=req, expected_record_count=3)
    loader = DatabaseLoader(loader_id="loader-foundation")
    result, events = loader.prepare_load_execution(load_plan)
    assert result.status is LoadStatus.FAILED
    assert events[-1].event_type is LoadEventType.LOAD_PREPARATION_FAILED


def test_source_contains_no_forbidden_runtime_integrations() -> None:
    module_paths = [
        Path("src/trading_system/database/load_contract.py"),
        Path("src/trading_system/database/load_models.py"),
        Path("src/trading_system/database/load_plan.py"),
        Path("src/trading_system/database/load_events.py"),
        Path("src/trading_system/database/loader.py"),
    ]
    combined = "\n".join(path.read_text(encoding="utf-8") for path in module_paths)
    forbidden = [
        "psycopg",
        "asyncpg",
        "create_engine",
        "Session(",
        ".execute(",
        "COPY ",
        "UPSERT",
        "open(",
        "Path(",
        "import os",
        "subprocess",
        "threading",
        "multiprocessing",
        "requests",
        "httpx",
        "aiohttp",
    ]
    for token in forbidden:
        assert token not in combined
