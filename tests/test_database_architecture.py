from copy import deepcopy
from pathlib import Path

from trading_system.database_architecture import (
    load_database_architecture,
    validate_database_architecture,
)

CONFIG_PATH = Path("configs/database_architecture.yaml")


def test_database_architecture_config_is_valid():
    config = load_database_architecture(CONFIG_PATH)
    result = validate_database_architecture(config)
    assert result.is_valid, result.errors


def test_required_schemas_are_present():
    config = load_database_architecture(CONFIG_PATH)
    required = {
        "ref",
        "market_raw",
        "market_clean",
        "market_live",
        "ingestion",
        "quality",
        "features",
        "signals",
        "audit",
        "config",
    }
    assert required <= set(config["schemas"])


def test_required_logical_domains_are_present():
    config = load_database_architecture(CONFIG_PATH)
    entities = config["entities"]
    required_entities = {
        "ref.asset",
        "ref.provider",
        "market_raw.raw_candle",
        "market_clean.clean_candle",
        "market_live.live_quote",
        "ingestion.ingestion_job",
        "quality.validation_report",
        "features.feature_value",
        "signals.generated_signal",
        "audit.audit_event",
        "config.configuration_version",
    }
    assert required_entities <= set(entities)


def test_schema_dependency_cycle_is_rejected():
    config = load_database_architecture(CONFIG_PATH)
    invalid = deepcopy(config)
    invalid["schemas"]["ref"]["depends_on"] = ["signals"]
    invalid["schemas"]["signals"]["depends_on"] = ["ref"]
    result = validate_database_architecture(invalid)
    assert not result.is_valid
    assert any("Circular schema dependency" in error for error in result.errors)


def test_live_to_historical_fk_is_rejected():
    config = load_database_architecture(CONFIG_PATH)
    invalid = deepcopy(config)
    invalid["entities"]["market_live.live_quote"]["foreign_keys"]["clean_candle_id"] = "market_clean.clean_candle"
    result = validate_database_architecture(invalid)
    assert not result.is_valid
    assert any("Live entity" in error for error in result.errors)


def test_historical_to_live_fk_is_rejected():
    config = load_database_architecture(CONFIG_PATH)
    invalid = deepcopy(config)
    invalid["entities"]["market_clean.clean_candle"]["foreign_keys"]["live_quote_id"] = "market_live.live_quote"
    result = validate_database_architecture(invalid)
    assert not result.is_valid
    assert any("Historical entity" in error for error in result.errors)


def test_entities_define_primary_keys_and_foreign_key_targets():
    config = load_database_architecture(CONFIG_PATH)
    entities = config["entities"]
    for entity_name, entity in entities.items():
        assert entity["primary_key"], entity_name
        for target in entity["foreign_keys"].values():
            assert target in entities, (entity_name, target)


def test_feature_families_cover_required_phase_3_scope():
    config = load_database_architecture(CONFIG_PATH)
    families = set(config["feature_storage_strategy"]["supported_families"])
    assert {
        "returns",
        "rolling_statistics",
        "lead_lag_features",
        "correlations",
        "z_scores",
        "stationarity_diagnostics",
    } <= families


def test_market_data_strategy_separates_raw_clean_and_derived():
    config = load_database_architecture(CONFIG_PATH)
    strategy = config["market_data_strategy"]
    assert strategy["raw_candles"]["storage_schema"] == "market_raw"
    assert strategy["cleaned_candles"]["storage_schema"] == "market_clean"
    assert strategy["derived_candles"]["source_timeframe"] == "1m canonical clean candles"


def test_partitioning_is_time_based_for_large_tables():
    config = load_database_architecture(CONFIG_PATH)
    partitioning = config["partitioning_strategy"]
    assert "time" in partitioning["partition_key"]
    assert "market_raw.raw_candle" in partitioning["large_tables"]
    assert "market_clean.clean_candle" in partitioning["large_tables"]


def test_forbidden_implementation_terms_are_rejected():
    config = load_database_architecture(CONFIG_PATH)
    invalid = deepcopy(config)
    invalid["schemas"]["ref"]["responsibility"] = "create table asset"
    result = validate_database_architecture(invalid)
    assert not result.is_valid
    assert any("Forbidden implementation term" in error for error in result.errors)


def test_anti_lookahead_fields_are_documented_and_placed():
    config = load_database_architecture(CONFIG_PATH)
    required = {"available_at", "as_of_time", "data_cutoff_time"}
    strategy = config["anti_lookahead_strategy"]
    assert required <= set(strategy["required_fields"])
    for entity_name in (
        "features.feature_value",
        "features.pair_feature_value",
        "signals.generated_signal",
    ):
        assert required <= set(config["entities"][entity_name]["important_fields"])
        assert required <= set(strategy["field_placement"][entity_name])


def test_missing_anti_lookahead_documentation_is_rejected():
    config = load_database_architecture(CONFIG_PATH)
    invalid = deepcopy(config)
    invalid["anti_lookahead_strategy"]["required_fields"].pop("available_at")
    result = validate_database_architecture(invalid)
    assert not result.is_valid
    assert any("anti_lookahead_strategy missing documented fields" in error for error in result.errors)


def test_signal_lineage_supports_single_asset_and_pair_features():
    config = load_database_architecture(CONFIG_PATH)
    refs = config["entities"]["signals.signal_feature_reference"]
    assert refs["foreign_keys"]["feature_value_id"] == "features.feature_value"
    assert refs["foreign_keys"]["pair_feature_value_id"] == "features.pair_feature_value"
    assert {"feature_value_id", "pair_feature_value_id", "lineage_role"} <= set(refs["important_fields"])


def test_missing_pair_feature_lineage_is_rejected():
    config = load_database_architecture(CONFIG_PATH)
    invalid = deepcopy(config)
    invalid["entities"]["signals.signal_feature_reference"]["foreign_keys"].pop("pair_feature_value_id")
    result = validate_database_architecture(invalid)
    assert not result.is_valid
    assert any("features.pair_feature_value" in error for error in result.errors)


def test_retention_strategy_defines_ownership_for_major_domains():
    config = load_database_architecture(CONFIG_PATH)
    required_domains = {
        "raw_data",
        "cleaned_data",
        "live_data",
        "ingestion_metadata",
        "data_quality",
        "features",
        "signals",
        "audit_logs",
        "system_configuration",
        "operational_logs",
    }
    assert required_domains <= set(config["retention_strategy"])
    for domain in required_domains:
        policy = config["retention_strategy"][domain]
        assert policy["owner"]
        assert policy["responsibility"]
        assert policy["future_policy"]


def test_missing_retention_owner_is_rejected():
    config = load_database_architecture(CONFIG_PATH)
    invalid = deepcopy(config)
    invalid["retention_strategy"]["signals"]["owner"] = ""
    result = validate_database_architecture(invalid)
    assert not result.is_valid
    assert any("retention_strategy.signals missing owner" in error for error in result.errors)
