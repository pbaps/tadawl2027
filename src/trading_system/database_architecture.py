"""Static validation for Phase 3 database architecture.

This module is architecture-only validation. It does not create SQL, database
objects, ORM models, migrations, PostgreSQL connections, ingestion pipelines,
or trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

REQUIRED_LOGICAL_DOMAINS = {
    "Asset Metadata": "ref.asset",
    "Provider Metadata": "ref.provider",
    "Historical Raw Market Data": "market_raw.raw_candle",
    "Historical Clean Market Data": "market_clean.clean_candle",
    "Live Market Data": "market_live.live_quote",
    "Ingestion Jobs": "ingestion.ingestion_job",
    "Data Quality Reports": "quality.validation_report",
    "Statistical Features": "features.feature_value",
    "Trading Signals": "signals.generated_signal",
    "Audit Logs": "audit.audit_event",
    "System Configuration": "config.configuration_version",
}

FORBIDDEN_IMPLEMENTATION_TERMS = {
    "create table",
    "sqlalchemy",
    "alembic",
    "postgresql://",
    "copy ",
    "upsert",
}

HISTORICAL_SCHEMAS = {"market_raw", "market_clean"}
LIVE_SCHEMA = "market_live"


@dataclass(frozen=True)
class ValidationResult:
    """Result returned by database architecture validation."""

    is_valid: bool
    errors: tuple[str, ...]

    def raise_for_errors(self) -> None:
        """Raise ValueError when validation failed."""

        if not self.is_valid:
            raise ValueError("Invalid database architecture:\n" + "\n".join(self.errors))


def load_database_architecture(path: str | Path) -> dict[str, Any]:
    """Load database architecture YAML."""

    with Path(path).open("r", encoding="utf-8") as file_handle:
        data = yaml.safe_load(file_handle)
    if not isinstance(data, dict):
        raise ValueError("Database architecture must be a YAML mapping.")
    return data


def validate_database_architecture(config: dict[str, Any]) -> ValidationResult:
    """Validate Phase 3 architecture consistency without implementation."""

    errors: list[str] = []
    _validate_architecture_only(config, errors)
    _validate_required_schemas(config, errors)
    _validate_entities(config, errors)
    _validate_schema_dependency_graph(config, errors)
    _validate_historical_live_separation(config, errors)
    _validate_required_domains(config, errors)
    _validate_storage_strategies(config, errors)
    _validate_anti_lookahead_strategy(config, errors)
    _validate_feature_lineage_strategy(config, errors)
    _validate_partitioning_and_retention(config, errors)
    return ValidationResult(is_valid=not errors, errors=tuple(errors))


def _validate_architecture_only(config: dict[str, Any], errors: list[str]) -> None:
    if config.get("architecture_only") is not True:
        errors.append("architecture_only must be true.")

    prohibited = set(config.get("implementation_prohibited", []))
    required = {
        "sql_scripts",
        "sqlalchemy_models",
        "alembic_migrations",
        "postgresql_connections",
        "ingestion_code",
        "trading_logic",
    }
    missing = required - prohibited
    if missing:
        errors.append(f"implementation_prohibited is missing: {sorted(missing)}")

    config_without_prohibition_list = dict(config)
    config_without_prohibition_list.pop("implementation_prohibited", None)
    serialized = yaml.safe_dump(config_without_prohibition_list, sort_keys=True).lower()
    for term in FORBIDDEN_IMPLEMENTATION_TERMS:
        if term in serialized:
            errors.append(f"Forbidden implementation term found in architecture config: {term!r}")


def _validate_required_schemas(config: dict[str, Any], errors: list[str]) -> None:
    schemas = config.get("schemas", {})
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
    if not isinstance(schemas, dict):
        errors.append("schemas must be a mapping.")
        return
    missing = required - set(schemas)
    if missing:
        errors.append(f"Missing required schemas: {sorted(missing)}")
    for schema_name, schema in schemas.items():
        if not isinstance(schema, dict):
            errors.append(f"Schema {schema_name} must be a mapping.")
            continue
        if not schema.get("responsibility"):
            errors.append(f"Schema {schema_name} must define responsibility.")
        depends_on = schema.get("depends_on", [])
        if not isinstance(depends_on, list):
            errors.append(f"Schema {schema_name}.depends_on must be a list.")
            continue
        for dependency in depends_on:
            if dependency not in schemas:
                errors.append(f"Schema {schema_name} depends on unknown schema {dependency}.")


def _validate_entities(config: dict[str, Any], errors: list[str]) -> None:
    entities = config.get("entities", {})
    schemas = config.get("schemas", {})
    if not isinstance(entities, dict):
        errors.append("entities must be a mapping.")
        return
    for entity_name, entity in entities.items():
        schema_name = entity_name.split(".", 1)[0]
        if schema_name not in schemas:
            errors.append(f"Entity {entity_name} belongs to unknown schema {schema_name}.")
        if not isinstance(entity, dict):
            errors.append(f"Entity {entity_name} must be a mapping.")
            continue
        for field in ("purpose", "primary_key", "important_fields", "foreign_keys", "relationships"):
            if field not in entity:
                errors.append(f"Entity {entity_name} is missing {field}.")
        if not entity.get("primary_key"):
            errors.append(f"Entity {entity_name} must define a primary key.")
        if not isinstance(entity.get("important_fields", []), list):
            errors.append(f"Entity {entity_name}.important_fields must be a list.")
        foreign_keys = entity.get("foreign_keys", {})
        if not isinstance(foreign_keys, dict):
            errors.append(f"Entity {entity_name}.foreign_keys must be a mapping.")
            continue
        for fk_field, target in foreign_keys.items():
            if target not in entities:
                errors.append(f"Entity {entity_name}.{fk_field} references unknown entity {target}.")


def _validate_schema_dependency_graph(config: dict[str, Any], errors: list[str]) -> None:
    schemas = config.get("schemas", {})
    if not isinstance(schemas, dict):
        return
    graph = {name: set(schema.get("depends_on", [])) for name, schema in schemas.items() if isinstance(schema, dict)}
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(node: str, path: tuple[str, ...]) -> None:
        if node in visiting:
            errors.append("Circular schema dependency detected: " + " -> ".join((*path, node)))
            return
        if node in visited:
            return
        visiting.add(node)
        for dependency in graph.get(node, set()):
            visit(dependency, (*path, node))
        visiting.remove(node)
        visited.add(node)

    for schema_name in graph:
        visit(schema_name, tuple())


def _validate_historical_live_separation(config: dict[str, Any], errors: list[str]) -> None:
    entities = config.get("entities", {})
    if not isinstance(entities, dict):
        return
    for entity_name, entity in entities.items():
        if not isinstance(entity, dict):
            continue
        entity_schema = entity_name.split(".", 1)[0]
        foreign_keys = entity.get("foreign_keys", {})
        if not isinstance(foreign_keys, dict):
            continue
        for target in foreign_keys.values():
            target_schema = target.split(".", 1)[0]
            if entity_schema == LIVE_SCHEMA and target_schema in HISTORICAL_SCHEMAS:
                errors.append(f"Live entity {entity_name} must not reference historical entity {target}.")
            if entity_schema in HISTORICAL_SCHEMAS and target_schema == LIVE_SCHEMA:
                errors.append(f"Historical entity {entity_name} must not reference live entity {target}.")

    strategy = config.get("live_data_strategy", {})
    if not isinstance(strategy, dict) or "market_live only" not in strategy.get("isolation_principle", ""):
        errors.append("live_data_strategy must explicitly isolate live data in market_live only.")


def _validate_required_domains(config: dict[str, Any], errors: list[str]) -> None:
    entities = config.get("entities", {})
    if not isinstance(entities, dict):
        return
    for domain_name, required_entity in REQUIRED_LOGICAL_DOMAINS.items():
        if required_entity not in entities:
            errors.append(f"Missing required logical domain {domain_name}: {required_entity}")


def _validate_storage_strategies(config: dict[str, Any], errors: list[str]) -> None:
    market_strategy = config.get("market_data_strategy", {})
    if not isinstance(market_strategy, dict):
        errors.append("market_data_strategy must be a mapping.")
        return
    for key in ("raw_candles", "cleaned_candles", "derived_candles"):
        if key not in market_strategy:
            errors.append(f"market_data_strategy missing {key}.")
    derived = market_strategy.get("derived_candles", {})
    if isinstance(derived, dict) and derived.get("source_timeframe") != "1m canonical clean candles":
        errors.append("derived candles must be sourced from 1m canonical clean candles.")

    feature_strategy = config.get("feature_storage_strategy", {})
    required_features = {
        "returns",
        "rolling_statistics",
        "lead_lag_features",
        "correlations",
        "z_scores",
        "stationarity_diagnostics",
    }
    if not isinstance(feature_strategy, dict):
        errors.append("feature_storage_strategy must be a mapping.")
    else:
        missing = required_features - set(feature_strategy.get("supported_families", []))
        if missing:
            errors.append(f"feature_storage_strategy missing feature families: {sorted(missing)}")

    signal_strategy = config.get("signal_storage_strategy", {})
    if not isinstance(signal_strategy, dict) or "generated_signal" not in signal_strategy.get("storage_model", ""):
        errors.append("signal_storage_strategy must include generated_signal storage.")


def _validate_partitioning_and_retention(config: dict[str, Any], errors: list[str]) -> None:
    partitioning = config.get("partitioning_strategy", {})
    if not isinstance(partitioning, dict):
        errors.append("partitioning_strategy must be a mapping.")
    else:
        if "time" not in partitioning.get("partition_key", ""):
            errors.append("partitioning_strategy.partition_key must be time-based.")
        large_tables = set(partitioning.get("large_tables", []))
        for required_table in ("market_raw.raw_candle", "market_clean.clean_candle", "features.feature_value"):
            if required_table not in large_tables:
                errors.append(f"partitioning_strategy.large_tables missing {required_table}.")

    retention = config.get("retention_strategy", {})
    if not isinstance(retention, dict):
        errors.append("retention_strategy must be a mapping.")
    else:
        required_domains = (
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
        )
        for key in required_domains:
            policy = retention.get(key)
            if not isinstance(policy, dict):
                errors.append(f"retention_strategy missing ownership policy for {key}.")
                continue
            for field in ("owner", "responsibility", "future_policy"):
                if not policy.get(field):
                    errors.append(f"retention_strategy.{key} missing {field}.")


def _validate_anti_lookahead_strategy(config: dict[str, Any], errors: list[str]) -> None:
    strategy = config.get("anti_lookahead_strategy", {})
    required_fields = {"available_at", "as_of_time", "data_cutoff_time"}
    if not isinstance(strategy, dict):
        errors.append("anti_lookahead_strategy must be a mapping.")
        return
    documented_fields = set(strategy.get("required_fields", {}))
    missing_docs = required_fields - documented_fields
    if missing_docs:
        errors.append(f"anti_lookahead_strategy missing documented fields: {sorted(missing_docs)}")

    entities = config.get("entities", {})
    placement = strategy.get("field_placement", {})
    if not isinstance(placement, dict):
        errors.append("anti_lookahead_strategy.field_placement must be a mapping.")
        return
    for entity_name in (
        "features.feature_value",
        "features.pair_feature_value",
        "signals.generated_signal",
    ):
        entity = entities.get(entity_name, {})
        entity_fields = set(entity.get("important_fields", [])) if isinstance(entity, dict) else set()
        placement_fields = set(placement.get(entity_name, []))
        missing_entity_fields = required_fields - entity_fields
        missing_placement_fields = required_fields - placement_fields
        if missing_entity_fields:
            errors.append(f"{entity_name} missing anti look-ahead fields: {sorted(missing_entity_fields)}")
        if missing_placement_fields:
            errors.append(f"anti_lookahead_strategy.field_placement.{entity_name} missing fields: {sorted(missing_placement_fields)}")


def _validate_feature_lineage_strategy(config: dict[str, Any], errors: list[str]) -> None:
    entities = config.get("entities", {})
    reference = entities.get("signals.signal_feature_reference", {})
    if not isinstance(reference, dict):
        errors.append("signals.signal_feature_reference must be defined for feature lineage.")
        return
    foreign_keys = reference.get("foreign_keys", {})
    if foreign_keys.get("feature_value_id") != "features.feature_value":
        errors.append("signal feature lineage must reference features.feature_value.")
    if foreign_keys.get("pair_feature_value_id") != "features.pair_feature_value":
        errors.append("signal feature lineage must reference features.pair_feature_value.")

    fields = set(reference.get("important_fields", []))
    for field in ("feature_value_id", "pair_feature_value_id", "lineage_role"):
        if field not in fields:
            errors.append(f"signals.signal_feature_reference missing lineage field {field}.")

    strategy = config.get("feature_lineage_strategy", {})
    if not isinstance(strategy, dict):
        errors.append("feature_lineage_strategy must be a mapping.")
        return
    targets = set(strategy.get("supported_feature_value_targets", []))
    required_targets = {"features.feature_value", "features.pair_feature_value"}
    missing_targets = required_targets - targets
    if missing_targets:
        errors.append(f"feature_lineage_strategy missing targets: {sorted(missing_targets)}")
