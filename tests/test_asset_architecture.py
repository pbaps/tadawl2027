from __future__ import annotations

import ast
from pathlib import Path
from typing import Any

import pytest

from trading_system.asset_architecture import (
    MINIMUM_ASSET_COUNTS,
    REQUIRED_DERIVED_TIMEFRAMES,
    REQUIRED_PROVIDERS,
    VALID_ASSET_CLASSES,
    VALID_CFTC_STATUSES,
    VALID_FEASIBILITY_STATUSES,
    load_architecture_config,
    validate_architecture_config,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PROJECT_ROOT / "configs" / "asset_data_architecture.yaml"
SOURCE_PATH = PROJECT_ROOT / "src" / "trading_system" / "asset_architecture.py"


def load_config() -> dict[str, Any]:
    return load_architecture_config(CONFIG_PATH)


def iter_assets(config: dict[str, Any]):
    for asset_class, assets in config["asset_universe"].items():
        for asset in assets:
            yield asset_class, asset


def test_phase_2b_asset_universe_config_is_valid() -> None:
    config = load_config()
    result = validate_architecture_config(config)
    assert result.is_valid, result.errors


def test_all_required_derived_timeframes_exist() -> None:
    config = load_config()
    timeframes = set(config["timeframes"])
    derived = set(config["canonical_timeframe_strategy"]["derived_timeframes"])

    assert REQUIRED_DERIVED_TIMEFRAMES.issubset(timeframes)
    assert REQUIRED_DERIVED_TIMEFRAMES.issubset(derived)


def test_canonical_timeframe_is_one_minute() -> None:
    config = load_config()
    assert config["canonical_timeframe_strategy"]["canonical_historical_timeframe"] == "1m"


def test_required_providers_exist() -> None:
    config = load_config()
    assert REQUIRED_PROVIDERS.issubset(set(config["providers"]))


def test_required_asset_classes_exist() -> None:
    config = load_config()
    assert set(MINIMUM_ASSET_COUNTS).issubset(set(config["asset_universe"]))
    assert set(config["asset_universe"]).issubset(VALID_ASSET_CLASSES)


@pytest.mark.parametrize("asset_class,minimum_count", sorted(MINIMUM_ASSET_COUNTS.items()))
def test_expected_minimum_asset_counts(asset_class: str, minimum_count: int) -> None:
    config = load_config()
    assert len(config["asset_universe"][asset_class]) >= minimum_count


def test_asset_uniqueness() -> None:
    config = load_config()
    asset_ids = [asset["asset_id"] for _, asset in iter_assets(config)]
    assert len(asset_ids) == len(set(asset_ids))
    assert len(asset_ids) == 84


def test_duplicate_asset_identifier_is_rejected() -> None:
    config = load_config()
    duplicate = dict(config["asset_universe"]["forex"][0])
    config["asset_universe"]["crypto"].append(duplicate)

    result = validate_architecture_config(config)

    assert not result.is_valid
    assert any("Duplicate asset_id" in error for error in result.errors)


def test_provider_symbol_validation_all_known_providers_only() -> None:
    config = load_config()
    for _, asset in iter_assets(config):
        assert set(asset["provider_symbols"]) == REQUIRED_PROVIDERS


def test_duplicate_provider_symbol_is_rejected() -> None:
    config = load_config()
    first = config["asset_universe"]["us_stocks"][0]
    second = config["asset_universe"]["us_stocks"][1]
    second["provider_symbols"]["yahoo_finance"] = first["provider_symbols"]["yahoo_finance"]

    result = validate_architecture_config(config)

    assert not result.is_valid
    assert any("Duplicate provider symbol" in error for error in result.errors)


def test_invalid_asset_class_is_rejected() -> None:
    config = load_config()
    config["asset_universe"]["invalid_class"] = []

    result = validate_architecture_config(config)

    assert not result.is_valid
    assert any("Unknown asset class" in error for error in result.errors)


def test_feasibility_matrix_covers_every_asset_provider_and_timeframe() -> None:
    config = load_config()
    matrix = config["data_source_feasibility_matrix"]
    timeframes = set(config["timeframes"])
    asset_ids = {asset["asset_id"] for _, asset in iter_assets(config)}

    assert set(matrix) == asset_ids
    for asset_id in asset_ids:
        assert set(matrix[asset_id]) == REQUIRED_PROVIDERS
        for provider_id in REQUIRED_PROVIDERS:
            assert set(matrix[asset_id][provider_id]) == timeframes


def test_feasibility_status_values_are_supported() -> None:
    config = load_config()
    observed_statuses: set[str] = set()

    for provider_entries in config["data_source_feasibility_matrix"].values():
        for timeframe_entries in provider_entries.values():
            for entry in timeframe_entries.values():
                observed_statuses.add(entry["status"])
                assert entry["status"] in VALID_FEASIBILITY_STATUSES
                assert "remarks" in entry

    assert {"available", "partially_available", "unavailable"}.issubset(observed_statuses)


def test_invalid_feasibility_status_is_rejected() -> None:
    config = load_config()
    config["data_source_feasibility_matrix"]["FX_EURUSD"]["dukascopy"]["1m"]["status"] = "maybe"

    result = validate_architecture_config(config)

    assert not result.is_valid
    assert any("invalid status" in error for error in result.errors)


def test_missing_feasibility_provider_is_rejected() -> None:
    config = load_config()
    del config["data_source_feasibility_matrix"]["FX_EURUSD"]["mt5"]

    result = validate_architecture_config(config)

    assert not result.is_valid
    assert any("missing providers" in error for error in result.errors)


def test_missing_feasibility_timeframe_is_rejected() -> None:
    config = load_config()
    del config["data_source_feasibility_matrix"]["FX_EURUSD"]["dukascopy"]["1m"]

    result = validate_architecture_config(config)

    assert not result.is_valid
    assert any("missing timeframes" in error for error in result.errors)


def test_cftc_schema_and_status_values() -> None:
    config = load_config()
    for _, asset in iter_assets(config):
        cftc = asset["cftc"]
        assert set(cftc) == {"mapping_status", "commodity_code"}
        assert cftc["mapping_status"] in VALID_CFTC_STATUSES
        if cftc["mapping_status"] != "mapped":
            assert cftc["commodity_code"] is None


def test_invalid_cftc_status_is_rejected() -> None:
    config = load_config()
    config["asset_universe"]["forex"][0]["cftc"]["mapping_status"] = "unknown"

    result = validate_architecture_config(config)

    assert not result.is_valid
    assert any("invalid CFTC status" in error for error in result.errors)


def test_mapped_cftc_requires_code() -> None:
    config = load_config()
    config["asset_universe"]["forex"][0]["cftc"]["mapping_status"] = "mapped"
    config["asset_universe"]["forex"][0]["cftc"]["commodity_code"] = None

    result = validate_architecture_config(config)

    assert not result.is_valid
    assert any("CFTC status mapped" in error for error in result.errors)


def test_unmapped_cftc_requires_null_code() -> None:
    config = load_config()
    config["asset_universe"]["forex"][0]["cftc"]["mapping_status"] = "unmapped"
    config["asset_universe"]["forex"][0]["cftc"]["commodity_code"] = "123456"

    result = validate_architecture_config(config)

    assert not result.is_valid
    assert any("unmapped" in error and "code is not null" in error for error in result.errors)


def test_placeholder_cftc_code_is_rejected() -> None:
    config = load_config()
    config["asset_universe"]["forex"][0]["cftc"]["mapping_status"] = "mapped"
    config["asset_universe"]["forex"][0]["cftc"]["commodity_code"] = "PLACEHOLDER_DO_NOT_TRADE"

    result = validate_architecture_config(config)

    assert not result.is_valid
    assert any("placeholder CFTC code" in error for error in result.errors)


def test_source_priority_policy_supports_required_levels() -> None:
    config = load_config()
    policy = config["source_priority_policy"]

    assert policy["global_priority"] == ["dukascopy", "mt5", "yahoo_finance"]
    assert set(policy["asset_class_priority_overrides"]) == VALID_ASSET_CLASSES
    assert isinstance(policy["asset_priority_overrides"], dict)


def test_unknown_provider_in_global_priority_is_rejected() -> None:
    config = load_config()
    config["source_priority_policy"]["global_priority"].append("unknown_provider")

    result = validate_architecture_config(config)

    assert not result.is_valid
    assert any("unknown provider" in error.lower() for error in result.errors)


def test_no_external_runtime_provider_calls() -> None:
    forbidden_provider_call_names = {
        "download",
        "history",
        "initialize",
        "login",
        "copy_rates_range",
        "copy_rates_from",
        "copy_rates_from_pos",
        "symbol_info_tick",
    }
    forbidden_network_modules = {"requests", "httpx", "urllib"}
    tree = ast.parse(SOURCE_PATH.read_text(encoding="utf-8"))

    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            function = node.func
            if isinstance(function, ast.Attribute):
                assert function.attr not in forbidden_provider_call_names
                if isinstance(function.value, ast.Name):
                    assert function.value.id not in forbidden_network_modules
            elif isinstance(function, ast.Name):
                assert function.id not in forbidden_provider_call_names


def test_no_runtime_provider_imports() -> None:
    forbidden_import_roots = {"MetaTrader5", "yfinance", "requests", "httpx"}
    tree = ast.parse(SOURCE_PATH.read_text(encoding="utf-8"))

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                assert alias.name.split(".")[0] not in forbidden_import_roots
        elif isinstance(node, ast.ImportFrom):
            assert (node.module or "").split(".")[0] not in forbidden_import_roots
