"""Phase 4 SQLAlchemy/Alembic schema tests.

Tests inspect metadata only. They do not connect to PostgreSQL and do not use SQLite.
"""

from __future__ import annotations

from pathlib import Path

from alembic.script import ScriptDirectory
from sqlalchemy import CheckConstraint, ForeignKeyConstraint, Index, UniqueConstraint
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateTable

from trading_system.db.base import metadata
import trading_system.db.models as models
from trading_system.db.enums import AssetClass, LineageRole, MappingStatus, SignalDirection

REQUIRED_SCHEMAS = {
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

EXPECTED_TABLE_COUNT = 36


def table(name: str):
    return metadata.tables[name]


def test_all_approved_tables_are_registered() -> None:
    assert len(metadata.tables) == EXPECTED_TABLE_COUNT
    assert {tbl.schema for tbl in metadata.tables.values()} == REQUIRED_SCHEMAS


def test_required_schema_names_are_present() -> None:
    required_tables = {
        "ref.asset",
        "ref.provider",
        "market_raw.raw_candle",
        "market_clean.clean_candle",
        "market_live.live_quote",
        "ingestion.ingestion_job",
        "quality.validation_report",
        "features.feature_value",
        "features.pair_feature_value",
        "signals.generated_signal",
        "signals.signal_feature_reference",
        "audit.audit_event",
        "config.configuration_version",
    }
    assert required_tables <= set(metadata.tables)


def test_primary_keys_exist_for_every_table() -> None:
    for tbl in metadata.tables.values():
        assert len(tbl.primary_key.columns) == 1, tbl.fullname


def test_foreign_key_targets_resolve() -> None:
    for tbl in metadata.tables.values():
        for fk in tbl.foreign_keys:
            assert fk.column.table.fullname in metadata.tables


def test_no_live_table_references_historical_tables() -> None:
    historical_schemas = {"market_raw", "market_clean"}
    for tbl in metadata.tables.values():
        if tbl.schema != "market_live":
            continue
        for fk in tbl.foreign_keys:
            assert fk.column.table.schema not in historical_schemas


def test_historical_tables_do_not_reference_live_tables() -> None:
    for schema in ("market_raw", "market_clean"):
        for tbl in metadata.tables.values():
            if tbl.schema != schema:
                continue
            for fk in tbl.foreign_keys:
                assert fk.column.table.schema != "market_live"


def test_unique_constraints_are_present_on_key_entities() -> None:
    assert any(isinstance(c, UniqueConstraint) for c in table("ref.asset_provider_symbol").constraints)
    assert any(isinstance(c, UniqueConstraint) for c in table("market_clean.clean_candle").constraints)
    assert any(isinstance(c, UniqueConstraint) for c in table("features.feature_value").constraints)
    assert any(isinstance(c, UniqueConstraint) for c in table("signals.signal_model").constraints)


def test_index_definitions_are_present_for_timeseries_access() -> None:
    expected = {
        "ix_raw_candle_series",
        "ix_clean_candle_series",
        "ix_derived_candle_series",
        "ix_live_quote_series",
        "ix_feature_value_lookup",
        "ix_pair_feature_value_lookup",
        "ix_generated_signal_lookup",
    }
    actual = {idx.name for tbl in metadata.tables.values() for idx in tbl.indexes}
    assert expected <= actual
    assert all(isinstance(idx, Index) for tbl in metadata.tables.values() for idx in tbl.indexes)


def test_enum_values_are_architecture_valid() -> None:
    assert {item.value for item in AssetClass} >= {"forex", "crypto", "metals", "bonds", "currency_indexes"}
    assert {item.value for item in MappingStatus} == {"mapped", "unmapped", "not_applicable"}
    assert {item.value for item in SignalDirection} == {"long", "short", "flat"}
    assert "input" in {item.value for item in LineageRole}


def test_timestamp_columns_are_timezone_aware() -> None:
    timestamp_fields = {"created_at", "updated_at", "available_at", "as_of_time", "data_cutoff_time"}
    for tbl in metadata.tables.values():
        for column in tbl.columns:
            if column.name in timestamp_fields:
                assert getattr(column.type, "timezone", False) is True


def test_anti_lookahead_columns_exist_where_approved() -> None:
    required_tables = (
        "features.feature_run",
        "features.feature_value",
        "features.pair_feature_value",
        "features.stationarity_diagnostic",
        "signals.signal_run",
        "signals.generated_signal",
    )
    for table_name in required_tables:
        columns = set(table(table_name).columns.keys())
        assert {"available_at", "as_of_time", "data_cutoff_time"} <= columns


def test_anti_lookahead_check_constraints_are_present() -> None:
    for table_name in ("features.feature_value", "signals.generated_signal"):
        checks = {c.name for c in table(table_name).constraints if isinstance(c, CheckConstraint)}
        assert any("available_after_as_of" in name for name in checks)
        assert any("cutoff_not_after_as_of" in name for name in checks)


def test_signal_feature_lineage_references_single_and_pair_features() -> None:
    lineage = table("signals.signal_feature_reference")
    columns = set(lineage.columns.keys())
    assert {"feature_value_id", "pair_feature_value_id", "lineage_role"} <= columns
    assert lineage.c.feature_value_id.nullable is True
    assert lineage.c.pair_feature_value_id.nullable is True
    fk_targets = {fk.column.table.fullname for fk in lineage.foreign_keys}
    assert "features.feature_value" in fk_targets
    assert "features.pair_feature_value" in fk_targets
    checks = {c.name for c in lineage.constraints if isinstance(c, CheckConstraint)}
    assert any("exactly_one_feature_lineage_target" in name for name in checks)


def test_signal_lineage_exactly_one_reference_rule_is_modelled() -> None:
    lineage = table("signals.signal_feature_reference")
    check_sql = " ".join(
        str(c.sqltext)
        for c in lineage.constraints
        if isinstance(c, CheckConstraint) and "exactly_one_feature_lineage_target" in c.name
    )
    assert "feature_value_id IS NOT NULL AND pair_feature_value_id IS NULL" in check_sql
    assert "feature_value_id IS NULL AND pair_feature_value_id IS NOT NULL" in check_sql

    def is_valid(feature_value_id: str | None, pair_feature_value_id: str | None) -> bool:
        return (feature_value_id is not None and pair_feature_value_id is None) or (
            feature_value_id is None and pair_feature_value_id is not None
        )

    assert is_valid("feature-value-1", None) is True
    assert is_valid(None, "pair-feature-value-1") is True
    assert is_valid(None, None) is False
    assert is_valid("feature-value-1", "pair-feature-value-1") is False


def test_postgresql_ddl_compiles_without_database_connection() -> None:
    dialect = postgresql.dialect()
    ddl = str(CreateTable(table("market_clean.clean_candle")).compile(dialect=dialect))
    assert "CREATE TABLE market_clean.clean_candle" in ddl
    assert "FOREIGN KEY(asset_id) REFERENCES ref.asset" in ddl


def test_alembic_initial_migration_registered() -> None:
    script = ScriptDirectory("alembic")
    heads = script.get_heads()
    assert heads == ["0001_initial_schema"]
    revision = script.get_revision("0001_initial_schema")
    assert revision is not None
    assert revision.down_revision is None


def test_alembic_environment_uses_project_metadata() -> None:
    env = Path("alembic/env.py").read_text(encoding="utf-8")
    assert "target_metadata = metadata" in env


def test_initial_migration_uses_explicit_alembic_operations() -> None:
    migration = Path("alembic/versions/0001_initial_schema.py").read_text(encoding="utf-8")
    forbidden_patterns = ["metadata.create_all", "metadata.drop_all", ".create_all(", ".drop_all("]
    for pattern in forbidden_patterns:
        assert pattern not in migration
    assert migration.count("op.create_table(") == EXPECTED_TABLE_COUNT
    assert "op.create_index(" in migration
    assert "op.drop_table(" in migration


def test_database_url_uses_postgresql_dialect() -> None:
    alembic_ini = Path("alembic.ini").read_text(encoding="utf-8")
    assert "sqlalchemy.url = postgresql+psycopg://" in alembic_ini
