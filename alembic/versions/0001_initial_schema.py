"""Initial PostgreSQL schema implementation for Phase 4.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-06-27
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None

APPROVED_SCHEMAS = (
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
)


def upgrade() -> None:
    """Create approved schemas and all registered Phase 4 tables."""

    for schema_name in APPROVED_SCHEMAS:
        op.execute(sa.schema.CreateSchema(schema_name, if_not_exists=True))

    op.create_table(
        'audit_event',
        sa.Column('audit_event_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('event_time', sa.DateTime(timezone=True), nullable=True),
        sa.Column('actor_type', sa.String(255), nullable=True),
        sa.Column('actor_id', sa.String(255), nullable=True),
        sa.Column('event_type', sa.String(255), nullable=True),
        sa.Column('entity_ref', sa.String(255), nullable=True),
        sa.Column('before_hash', sa.String(255), nullable=True),
        sa.Column('after_hash', sa.String(255), nullable=True),
        sa.Column('details', sa.JSON(), nullable=True),
        schema='audit',
    )

    op.create_table(
        'feature_definition',
        sa.Column('feature_definition_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('feature_name', sa.String(255), nullable=True),
        sa.Column('feature_family', sa.String(255), nullable=True),
        sa.Column('parameters', sa.JSON(), nullable=True),
        sa.Column('version', sa.String(255), nullable=True),
        sa.Column('output_type', sa.String(255), nullable=True),
        sa.Column('status', sa.String(10), nullable=True),
        sa.UniqueConstraint('feature_name', 'version', name='uq_feature_definition_feature_name_version'),
        schema='features',
    )

    op.create_table(
        'cleaning_run',
        sa.Column('cleaning_run_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('run_started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('run_completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('ruleset_version', sa.String(255), nullable=True),
        sa.Column('status', sa.String(9), nullable=True),
        schema='market_clean',
    )

    op.create_table(
        'asset',
        sa.Column('asset_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('display_name', sa.String(255), nullable=True),
        sa.Column('asset_class', sa.String(18), nullable=True),
        sa.Column('base_currency', sa.String(255), nullable=True),
        sa.Column('quote_currency', sa.String(255), nullable=True),
        sa.Column('status', sa.String(10), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint('display_name', name='uq_asset_display_name'),
        schema='ref',
    )
    op.create_index('ix_asset_class_status', 'asset', ['asset_class', 'status'], unique=False, schema='ref')

    op.create_table(
        'asset_cftc_mapping',
        sa.Column('asset_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('mapping_status', sa.String(14), nullable=True),
        sa.Column('commodity_code', sa.String(255), nullable=True),
        sa.Column('verification_status', sa.String(10), nullable=True),
        sa.Column('notes', sa.String(255), nullable=True),
        schema='ref',
    )

    op.create_table(
        'market_calendar',
        sa.Column('calendar_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('calendar_code', sa.String(255), nullable=True),
        sa.Column('timezone', sa.String(255), nullable=True),
        sa.Column('session_policy_status', sa.String(255), nullable=True),
        sa.Column('notes', sa.String(255), nullable=True),
        sa.UniqueConstraint('calendar_code', name='uq_market_calendar_calendar_code'),
        schema='ref',
    )

    op.create_table(
        'provider',
        sa.Column('provider_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('provider_name', sa.String(255), nullable=True),
        sa.Column('provider_type', sa.String(255), nullable=True),
        sa.Column('capability_profile', sa.JSON(), nullable=True),
        sa.Column('status', sa.String(10), nullable=True),
        sa.UniqueConstraint('provider_name', name='uq_provider_provider_name'),
        schema='ref',
    )

    op.create_table(
        'timeframe',
        sa.Column('timeframe_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('timeframe_code', sa.String(255), nullable=True),
        sa.Column('seconds', sa.Integer(), nullable=True),
        sa.Column('category', sa.String(255), nullable=True),
        sa.Column('is_canonical', sa.Boolean(), nullable=True),
        sa.Column('aggregation_rule', sa.String(255), nullable=True),
        sa.UniqueConstraint('timeframe_code', name='uq_timeframe_timeframe_code'),
        schema='ref',
    )

    op.create_table(
        'signal_model',
        sa.Column('signal_model_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('model_name', sa.String(255), nullable=True),
        sa.Column('model_version', sa.String(255), nullable=True),
        sa.Column('signal_family', sa.String(255), nullable=True),
        sa.Column('parameters', sa.JSON(), nullable=True),
        sa.Column('status', sa.String(10), nullable=True),
        sa.UniqueConstraint('model_name', 'model_version', name='uq_signal_model_model_name_model_version'),
        schema='signals',
    )

    op.create_table(
        'configuration_version',
        sa.Column('configuration_version_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('audit_event_id', sa.String(64), nullable=False),
        sa.Column('config_domain', sa.String(255), nullable=True),
        sa.Column('version_label', sa.String(255), nullable=True),
        sa.Column('content_hash', sa.String(255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_by', sa.String(255), nullable=True),
        sa.Column('activation_status', sa.String(10), nullable=True),
        sa.ForeignKeyConstraint(['audit_event_id'], ['audit.audit_event.audit_event_id'], name='fk_configuration_version_audit_event_id_audit_event'),
        sa.UniqueConstraint('config_domain', 'version_label', name='uq_configuration_version_config_domain_version_label'),
        schema='config',
    )

    op.create_table(
        'feature_run',
        sa.Column('feature_run_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('feature_definition_id', sa.String(64), nullable=False),
        sa.Column('source_timeframe_id', sa.String(64), nullable=False),
        sa.Column('range_start', sa.DateTime(timezone=True), nullable=True),
        sa.Column('range_end', sa.DateTime(timezone=True), nullable=True),
        sa.Column('run_started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.String(9), nullable=True),
        sa.Column('as_of_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('data_cutoff_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('available_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint('available_at >= as_of_time', name='ck_feature_run_available_after_as_of'),
        sa.CheckConstraint('data_cutoff_time <= as_of_time', name='ck_feature_run_cutoff_not_after_as_of'),
        sa.ForeignKeyConstraint(['feature_definition_id'], ['features.feature_definition.feature_definition_id'], name='fk_feature_run_feature_definition_id_feature_definition'),
        sa.ForeignKeyConstraint(['source_timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_feature_run_source_timeframe_id_timeframe'),
        schema='features',
    )

    op.create_table(
        'pair_feature_value',
        sa.Column('pair_feature_value_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id_left', sa.String(64), nullable=False),
        sa.Column('asset_id_right', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('feature_definition_id', sa.String(64), nullable=False),
        sa.Column('feature_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('value_numeric', sa.Numeric(20, 10), nullable=True),
        sa.Column('value_json', sa.JSON(), nullable=True),
        sa.Column('as_of_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('data_cutoff_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('available_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint('available_at >= as_of_time', name='ck_pair_feature_value_available_after_as_of'),
        sa.CheckConstraint('data_cutoff_time <= as_of_time', name='ck_pair_feature_value_cutoff_not_after_as_of'),
        sa.ForeignKeyConstraint(['asset_id_left'], ['ref.asset.asset_id'], name='fk_pair_feature_value_asset_id_left_asset'),
        sa.ForeignKeyConstraint(['asset_id_right'], ['ref.asset.asset_id'], name='fk_pair_feature_value_asset_id_right_asset'),
        sa.ForeignKeyConstraint(['feature_definition_id'], ['features.feature_definition.feature_definition_id'], name='fk_pair_feature_value_feature_definition_id_feature_definition'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_pair_feature_value_timeframe_id_timeframe'),
        sa.UniqueConstraint('asset_id_left', 'asset_id_right', 'timeframe_id', 'feature_definition_id', 'feature_time', 'as_of_time', name='uq_pair_feature_value_asset_id_left_asset_id_right_timeframe_id_feature_definition_id_feature_time_as_of_time'),
        schema='features',
    )
    op.create_index('ix_pair_feature_value_lookup', 'pair_feature_value', ['feature_definition_id', 'asset_id_left', 'asset_id_right', 'timeframe_id', 'feature_time'], unique=False, schema='features')

    op.create_table(
        'ingestion_checkpoint',
        sa.Column('ingestion_checkpoint_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('provider_id', sa.String(64), nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('last_successful_observed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('checkpoint_state', sa.JSON(), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_ingestion_checkpoint_asset_id_asset'),
        sa.ForeignKeyConstraint(['provider_id'], ['ref.provider.provider_id'], name='fk_ingestion_checkpoint_provider_id_provider'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_ingestion_checkpoint_timeframe_id_timeframe'),
        schema='ingestion',
    )

    op.create_table(
        'ingestion_job',
        sa.Column('ingestion_job_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('provider_id', sa.String(64), nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('job_type', sa.String(255), nullable=True),
        sa.Column('range_start', sa.DateTime(timezone=True), nullable=True),
        sa.Column('range_end', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.String(9), nullable=True),
        sa.Column('priority', sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_ingestion_job_asset_id_asset'),
        sa.ForeignKeyConstraint(['provider_id'], ['ref.provider.provider_id'], name='fk_ingestion_job_provider_id_provider'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_ingestion_job_timeframe_id_timeframe'),
        schema='ingestion',
    )
    op.create_index('ix_ingestion_job_status_lookup', 'ingestion_job', ['status', 'provider_id', 'asset_id', 'timeframe_id'], unique=False, schema='ingestion')

    op.create_table(
        'aggregation_run',
        sa.Column('aggregation_run_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('source_timeframe_id', sa.String(64), nullable=False),
        sa.Column('target_timeframe_id', sa.String(64), nullable=False),
        sa.Column('calendar_policy_version', sa.String(255), nullable=True),
        sa.Column('status', sa.String(9), nullable=True),
        sa.ForeignKeyConstraint(['source_timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_aggregation_run_source_timeframe_id_timeframe'),
        sa.ForeignKeyConstraint(['target_timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_aggregation_run_target_timeframe_id_timeframe'),
        schema='market_clean',
    )

    op.create_table(
        'candle_lineage',
        sa.Column('source_lineage_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('cleaning_run_id', sa.String(64), nullable=False),
        sa.Column('raw_source_count', sa.Integer(), nullable=True),
        sa.Column('provider_priority_used', sa.String(255), nullable=True),
        sa.Column('transformation_notes', sa.String(255), nullable=True),
        sa.ForeignKeyConstraint(['cleaning_run_id'], ['market_clean.cleaning_run.cleaning_run_id'], name='fk_candle_lineage_cleaning_run_id_cleaning_run'),
        schema='market_clean',
    )

    op.create_table(
        'live_candle_buffer',
        sa.Column('live_candle_buffer_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('provider_id', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('candle_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('open', sa.Numeric(20, 10), nullable=True),
        sa.Column('high', sa.Numeric(20, 10), nullable=True),
        sa.Column('low', sa.Numeric(20, 10), nullable=True),
        sa.Column('close', sa.Numeric(20, 10), nullable=True),
        sa.Column('volume', sa.Numeric(20, 10), nullable=True),
        sa.Column('state', sa.String(10), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_live_candle_buffer_asset_id_asset'),
        sa.ForeignKeyConstraint(['provider_id'], ['ref.provider.provider_id'], name='fk_live_candle_buffer_provider_id_provider'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_live_candle_buffer_timeframe_id_timeframe'),
        schema='market_live',
    )

    op.create_table(
        'live_quote',
        sa.Column('live_quote_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('provider_id', sa.String(64), nullable=False),
        sa.Column('provider_symbol', sa.String(255), nullable=True),
        sa.Column('observed_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('bid', sa.Numeric(20, 10), nullable=True),
        sa.Column('ask', sa.Numeric(20, 10), nullable=True),
        sa.Column('last', sa.Numeric(20, 10), nullable=True),
        sa.Column('volume', sa.Numeric(20, 10), nullable=True),
        sa.Column('received_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_live_quote_asset_id_asset'),
        sa.ForeignKeyConstraint(['provider_id'], ['ref.provider.provider_id'], name='fk_live_quote_provider_id_provider'),
        schema='market_live',
    )
    op.create_index('ix_live_quote_series', 'live_quote', ['asset_id', 'provider_id', 'observed_at'], unique=False, schema='market_live')

    op.create_table(
        'live_session',
        sa.Column('live_session_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('provider_id', sa.String(64), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('ended_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.String(10), nullable=True),
        sa.Column('heartbeat_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['provider_id'], ['ref.provider.provider_id'], name='fk_live_session_provider_id_provider'),
        schema='market_live',
    )

    op.create_table(
        'missing_candle_gap',
        sa.Column('missing_candle_gap_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('provider_id', sa.String(64), nullable=False),
        sa.Column('gap_start', sa.DateTime(timezone=True), nullable=True),
        sa.Column('gap_end', sa.DateTime(timezone=True), nullable=True),
        sa.Column('expected_count', sa.Integer(), nullable=True),
        sa.Column('missing_count', sa.Integer(), nullable=True),
        sa.Column('resolution_status', sa.String(10), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_missing_candle_gap_asset_id_asset'),
        sa.ForeignKeyConstraint(['provider_id'], ['ref.provider.provider_id'], name='fk_missing_candle_gap_provider_id_provider'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_missing_candle_gap_timeframe_id_timeframe'),
        schema='quality',
    )

    op.create_table(
        'validation_report',
        sa.Column('validation_report_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('scope_type', sa.String(255), nullable=True),
        sa.Column('scope_id', sa.String(255), nullable=True),
        sa.Column('report_started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('report_completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.String(9), nullable=True),
        sa.Column('summary', sa.JSON(), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_validation_report_asset_id_asset'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_validation_report_timeframe_id_timeframe'),
        schema='quality',
    )

    op.create_table(
        'asset_provider_symbol',
        sa.Column('asset_provider_symbol_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('provider_id', sa.String(64), nullable=False),
        sa.Column('provider_symbol', sa.String(255), nullable=True),
        sa.Column('symbol_status', sa.String(10), nullable=True),
        sa.Column('effective_from', sa.DateTime(timezone=True), nullable=True),
        sa.Column('effective_to', sa.DateTime(timezone=True), nullable=True),
        sa.Column('notes', sa.String(255), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_asset_provider_symbol_asset_id_asset'),
        sa.ForeignKeyConstraint(['provider_id'], ['ref.provider.provider_id'], name='fk_asset_provider_symbol_provider_id_provider'),
        sa.UniqueConstraint('provider_id', 'provider_symbol', name='uq_asset_provider_symbol_provider_id_provider_symbol'),
        schema='ref',
    )
    op.create_index('ix_asset_provider_symbol_lookup', 'asset_provider_symbol', ['provider_id', 'provider_symbol'], unique=False, schema='ref')

    op.create_table(
        'exchange',
        sa.Column('exchange_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('calendar_id', sa.String(64), nullable=False),
        sa.Column('exchange_code', sa.String(255), nullable=True),
        sa.Column('display_name', sa.String(255), nullable=True),
        sa.Column('timezone', sa.String(255), nullable=True),
        sa.Column('country', sa.String(255), nullable=True),
        sa.ForeignKeyConstraint(['calendar_id'], ['ref.market_calendar.calendar_id'], name='fk_exchange_calendar_id_market_calendar'),
        sa.UniqueConstraint('exchange_code', name='uq_exchange_exchange_code'),
        schema='ref',
    )

    op.create_table(
        'signal_run',
        sa.Column('signal_run_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('signal_model_id', sa.String(64), nullable=False),
        sa.Column('range_start', sa.DateTime(timezone=True), nullable=True),
        sa.Column('range_end', sa.DateTime(timezone=True), nullable=True),
        sa.Column('run_started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.String(9), nullable=True),
        sa.Column('as_of_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('data_cutoff_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('available_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint('available_at >= as_of_time', name='ck_signal_run_available_after_as_of'),
        sa.CheckConstraint('data_cutoff_time <= as_of_time', name='ck_signal_run_cutoff_not_after_as_of'),
        sa.ForeignKeyConstraint(['signal_model_id'], ['signals.signal_model.signal_model_id'], name='fk_signal_run_signal_model_id_signal_model'),
        schema='signals',
    )

    op.create_table(
        'active_configuration',
        sa.Column('active_configuration_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('configuration_version_id', sa.String(64), nullable=False),
        sa.Column('config_domain', sa.String(255), nullable=True),
        sa.Column('activated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('activated_by', sa.String(255), nullable=True),
        sa.ForeignKeyConstraint(['configuration_version_id'], ['config.configuration_version.configuration_version_id'], name='fk_active_configuration_configuration_version_id_configuration_version'),
        sa.UniqueConstraint('config_domain', name='uq_active_configuration_config_domain'),
        schema='config',
    )

    op.create_table(
        'feature_value',
        sa.Column('feature_value_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('feature_definition_id', sa.String(64), nullable=False),
        sa.Column('feature_run_id', sa.String(64), nullable=False),
        sa.Column('feature_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('value_numeric', sa.Numeric(20, 10), nullable=True),
        sa.Column('value_json', sa.JSON(), nullable=True),
        sa.Column('as_of_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('data_cutoff_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('available_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint('available_at >= as_of_time', name='ck_feature_value_available_after_as_of'),
        sa.CheckConstraint('data_cutoff_time <= as_of_time', name='ck_feature_value_cutoff_not_after_as_of'),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_feature_value_asset_id_asset'),
        sa.ForeignKeyConstraint(['feature_definition_id'], ['features.feature_definition.feature_definition_id'], name='fk_feature_value_feature_definition_id_feature_definition'),
        sa.ForeignKeyConstraint(['feature_run_id'], ['features.feature_run.feature_run_id'], name='fk_feature_value_feature_run_id_feature_run'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_feature_value_timeframe_id_timeframe'),
        sa.UniqueConstraint('asset_id', 'timeframe_id', 'feature_definition_id', 'feature_time', 'as_of_time', name='uq_feature_value_asset_id_timeframe_id_feature_definition_id_feature_time_as_of_time'),
        schema='features',
    )
    op.create_index('ix_feature_value_lookup', 'feature_value', ['feature_definition_id', 'asset_id', 'timeframe_id', 'feature_time'], unique=False, schema='features')

    op.create_table(
        'stationarity_diagnostic',
        sa.Column('stationarity_diagnostic_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('feature_run_id', sa.String(64), nullable=False),
        sa.Column('diagnostic_time', sa.DateTime(timezone=True), nullable=True),
        sa.Column('method', sa.String(255), nullable=True),
        sa.Column('statistic', sa.Numeric(20, 10), nullable=True),
        sa.Column('p_value', sa.Numeric(20, 10), nullable=True),
        sa.Column('conclusion', sa.String(255), nullable=True),
        sa.Column('as_of_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('data_cutoff_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('available_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint('available_at >= as_of_time', name='ck_stationarity_diagnostic_available_after_as_of'),
        sa.CheckConstraint('data_cutoff_time <= as_of_time', name='ck_stationarity_diagnostic_cutoff_not_after_as_of'),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_stationarity_diagnostic_asset_id_asset'),
        sa.ForeignKeyConstraint(['feature_run_id'], ['features.feature_run.feature_run_id'], name='fk_stationarity_diagnostic_feature_run_id_feature_run'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_stationarity_diagnostic_timeframe_id_timeframe'),
        schema='features',
    )

    op.create_table(
        'ingestion_attempt',
        sa.Column('ingestion_attempt_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('ingestion_job_id', sa.String(64), nullable=False),
        sa.Column('attempt_number', sa.Integer(), nullable=True),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('status', sa.String(9), nullable=True),
        sa.Column('error_class', sa.String(255), nullable=True),
        sa.ForeignKeyConstraint(['ingestion_job_id'], ['ingestion.ingestion_job.ingestion_job_id'], name='fk_ingestion_attempt_ingestion_job_id_ingestion_job'),
        schema='ingestion',
    )

    op.create_table(
        'clean_candle',
        sa.Column('clean_candle_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('source_lineage_id', sa.String(64), nullable=False),
        sa.Column('candle_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('open', sa.Numeric(20, 10), nullable=True),
        sa.Column('high', sa.Numeric(20, 10), nullable=True),
        sa.Column('low', sa.Numeric(20, 10), nullable=True),
        sa.Column('close', sa.Numeric(20, 10), nullable=True),
        sa.Column('volume', sa.Numeric(20, 10), nullable=True),
        sa.Column('quality_status', sa.String(11), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_clean_candle_asset_id_asset'),
        sa.ForeignKeyConstraint(['source_lineage_id'], ['market_clean.candle_lineage.source_lineage_id'], name='fk_clean_candle_source_lineage_id_candle_lineage'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_clean_candle_timeframe_id_timeframe'),
        sa.UniqueConstraint('asset_id', 'timeframe_id', 'candle_time', name='uq_clean_candle_asset_id_timeframe_id_candle_time'),
        schema='market_clean',
    )
    op.create_index('ix_clean_candle_series', 'clean_candle', ['asset_id', 'timeframe_id', 'candle_time'], unique=False, schema='market_clean')

    op.create_table(
        'derived_candle',
        sa.Column('derived_candle_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('aggregation_run_id', sa.String(64), nullable=False),
        sa.Column('candle_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('open', sa.Numeric(20, 10), nullable=True),
        sa.Column('high', sa.Numeric(20, 10), nullable=True),
        sa.Column('low', sa.Numeric(20, 10), nullable=True),
        sa.Column('close', sa.Numeric(20, 10), nullable=True),
        sa.Column('volume', sa.Numeric(20, 10), nullable=True),
        sa.Column('completeness_ratio', sa.Numeric(20, 10), nullable=True),
        sa.ForeignKeyConstraint(['aggregation_run_id'], ['market_clean.aggregation_run.aggregation_run_id'], name='fk_derived_candle_aggregation_run_id_aggregation_run'),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_derived_candle_asset_id_asset'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_derived_candle_timeframe_id_timeframe'),
        sa.UniqueConstraint('asset_id', 'timeframe_id', 'candle_time', name='uq_derived_candle_asset_id_timeframe_id_candle_time'),
        schema='market_clean',
    )
    op.create_index('ix_derived_candle_series', 'derived_candle', ['asset_id', 'timeframe_id', 'candle_time'], unique=False, schema='market_clean')

    op.create_table(
        'raw_candle',
        sa.Column('raw_candle_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('provider_id', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('ingestion_job_id', sa.String(64), nullable=False),
        sa.Column('provider_symbol', sa.String(255), nullable=True),
        sa.Column('observed_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('open', sa.Numeric(20, 10), nullable=True),
        sa.Column('high', sa.Numeric(20, 10), nullable=True),
        sa.Column('low', sa.Numeric(20, 10), nullable=True),
        sa.Column('close', sa.Numeric(20, 10), nullable=True),
        sa.Column('volume', sa.Numeric(20, 10), nullable=True),
        sa.Column('raw_payload_hash', sa.String(255), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_raw_candle_asset_id_asset'),
        sa.ForeignKeyConstraint(['ingestion_job_id'], ['ingestion.ingestion_job.ingestion_job_id'], name='fk_raw_candle_ingestion_job_id_ingestion_job'),
        sa.ForeignKeyConstraint(['provider_id'], ['ref.provider.provider_id'], name='fk_raw_candle_provider_id_provider'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_raw_candle_timeframe_id_timeframe'),
        sa.UniqueConstraint('asset_id', 'provider_id', 'timeframe_id', 'observed_at', 'raw_payload_hash', name='uq_raw_candle_asset_id_provider_id_timeframe_id_observed_at_raw_payload_hash'),
        schema='market_raw',
    )
    op.create_index('ix_raw_candle_series', 'raw_candle', ['asset_id', 'provider_id', 'timeframe_id', 'observed_at'], unique=False, schema='market_raw')

    op.create_table(
        'raw_tick',
        sa.Column('raw_tick_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('provider_id', sa.String(64), nullable=False),
        sa.Column('ingestion_job_id', sa.String(64), nullable=False),
        sa.Column('observed_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('bid', sa.Numeric(20, 10), nullable=True),
        sa.Column('ask', sa.Numeric(20, 10), nullable=True),
        sa.Column('last', sa.Numeric(20, 10), nullable=True),
        sa.Column('volume', sa.Numeric(20, 10), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_raw_tick_asset_id_asset'),
        sa.ForeignKeyConstraint(['ingestion_job_id'], ['ingestion.ingestion_job.ingestion_job_id'], name='fk_raw_tick_ingestion_job_id_ingestion_job'),
        sa.ForeignKeyConstraint(['provider_id'], ['ref.provider.provider_id'], name='fk_raw_tick_provider_id_provider'),
        schema='market_raw',
    )

    op.create_table(
        'data_quality_event',
        sa.Column('data_quality_event_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('validation_report_id', sa.String(64), nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('provider_id', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('event_type', sa.String(255), nullable=True),
        sa.Column('severity', sa.String(8), nullable=True),
        sa.Column('observed_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('details', sa.JSON(), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_data_quality_event_asset_id_asset'),
        sa.ForeignKeyConstraint(['provider_id'], ['ref.provider.provider_id'], name='fk_data_quality_event_provider_id_provider'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_data_quality_event_timeframe_id_timeframe'),
        sa.ForeignKeyConstraint(['validation_report_id'], ['quality.validation_report.validation_report_id'], name='fk_data_quality_event_validation_report_id_validation_report'),
        schema='quality',
    )
    op.create_index('ix_quality_event_asset_time', 'data_quality_event', ['asset_id', 'timeframe_id', 'observed_at', 'severity'], unique=False, schema='quality')

    op.create_table(
        'asset_listing',
        sa.Column('asset_listing_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('exchange_id', sa.String(64), nullable=False),
        sa.Column('listing_symbol', sa.String(255), nullable=True),
        sa.Column('listing_status', sa.String(10), nullable=True),
        sa.Column('primary_listing', sa.Boolean(), nullable=True),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_asset_listing_asset_id_asset'),
        sa.ForeignKeyConstraint(['exchange_id'], ['ref.exchange.exchange_id'], name='fk_asset_listing_exchange_id_exchange'),
        sa.UniqueConstraint('asset_id', 'exchange_id', 'listing_symbol', name='uq_asset_listing_asset_id_exchange_id_listing_symbol'),
        schema='ref',
    )

    op.create_table(
        'generated_signal',
        sa.Column('generated_signal_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('asset_id', sa.String(64), nullable=False),
        sa.Column('timeframe_id', sa.String(64), nullable=False),
        sa.Column('signal_model_id', sa.String(64), nullable=False),
        sa.Column('signal_run_id', sa.String(64), nullable=False),
        sa.Column('signal_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('direction', sa.String(5), nullable=True),
        sa.Column('strength', sa.Numeric(20, 10), nullable=True),
        sa.Column('confidence', sa.Numeric(20, 10), nullable=True),
        sa.Column('horizon', sa.String(255), nullable=True),
        sa.Column('status', sa.String(10), nullable=True),
        sa.Column('as_of_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('data_cutoff_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('available_at', sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint('available_at >= as_of_time', name='ck_generated_signal_available_after_as_of'),
        sa.CheckConstraint('data_cutoff_time <= as_of_time', name='ck_generated_signal_cutoff_not_after_as_of'),
        sa.ForeignKeyConstraint(['asset_id'], ['ref.asset.asset_id'], name='fk_generated_signal_asset_id_asset'),
        sa.ForeignKeyConstraint(['signal_model_id'], ['signals.signal_model.signal_model_id'], name='fk_generated_signal_signal_model_id_signal_model'),
        sa.ForeignKeyConstraint(['signal_run_id'], ['signals.signal_run.signal_run_id'], name='fk_generated_signal_signal_run_id_signal_run'),
        sa.ForeignKeyConstraint(['timeframe_id'], ['ref.timeframe.timeframe_id'], name='fk_generated_signal_timeframe_id_timeframe'),
        schema='signals',
    )
    op.create_index('ix_generated_signal_lookup', 'generated_signal', ['asset_id', 'timeframe_id', 'signal_time', 'signal_model_id'], unique=False, schema='signals')

    op.create_table(
        'signal_feature_reference',
        sa.Column('signal_feature_reference_id', sa.String(64), primary_key=True, nullable=False),
        sa.Column('generated_signal_id', sa.String(64), nullable=False),
        sa.Column('feature_definition_id', sa.String(64), nullable=False),
        sa.Column('feature_value_id', sa.String(64), nullable=True),
        sa.Column('pair_feature_value_id', sa.String(64), nullable=True),
        sa.Column('contribution_weight', sa.Numeric(20, 10), nullable=True),
        sa.Column('notes', sa.String(255), nullable=True),
        sa.Column('lineage_role', sa.String(13), nullable=True),
        sa.CheckConstraint('((feature_value_id IS NOT NULL AND pair_feature_value_id IS NULL) OR (feature_value_id IS NULL AND pair_feature_value_id IS NOT NULL))', name='ck_signal_feature_reference_exactly_one_feature_lineage_target'),
        sa.ForeignKeyConstraint(['feature_definition_id'], ['features.feature_definition.feature_definition_id'], name='fk_signal_feature_reference_feature_definition_id_feature_definition'),
        sa.ForeignKeyConstraint(['feature_value_id'], ['features.feature_value.feature_value_id'], name='fk_signal_feature_reference_feature_value_id_feature_value'),
        sa.ForeignKeyConstraint(['generated_signal_id'], ['signals.generated_signal.generated_signal_id'], name='fk_signal_feature_reference_generated_signal_id_generated_signal'),
        sa.ForeignKeyConstraint(['pair_feature_value_id'], ['features.pair_feature_value.pair_feature_value_id'], name='fk_signal_feature_reference_pair_feature_value_id_pair_feature_value'),
        schema='signals',
    )



def downgrade() -> None:
    """Drop Phase 4 tables and approved schemas in reverse dependency order."""

    op.drop_table('signal_feature_reference', schema='signals')
    op.drop_index('ix_generated_signal_lookup', table_name='generated_signal', schema='signals')
    op.drop_table('generated_signal', schema='signals')
    op.drop_table('asset_listing', schema='ref')
    op.drop_index('ix_quality_event_asset_time', table_name='data_quality_event', schema='quality')
    op.drop_table('data_quality_event', schema='quality')
    op.drop_table('raw_tick', schema='market_raw')
    op.drop_index('ix_raw_candle_series', table_name='raw_candle', schema='market_raw')
    op.drop_table('raw_candle', schema='market_raw')
    op.drop_index('ix_derived_candle_series', table_name='derived_candle', schema='market_clean')
    op.drop_table('derived_candle', schema='market_clean')
    op.drop_index('ix_clean_candle_series', table_name='clean_candle', schema='market_clean')
    op.drop_table('clean_candle', schema='market_clean')
    op.drop_table('ingestion_attempt', schema='ingestion')
    op.drop_table('stationarity_diagnostic', schema='features')
    op.drop_index('ix_feature_value_lookup', table_name='feature_value', schema='features')
    op.drop_table('feature_value', schema='features')
    op.drop_table('active_configuration', schema='config')
    op.drop_table('signal_run', schema='signals')
    op.drop_table('exchange', schema='ref')
    op.drop_index('ix_asset_provider_symbol_lookup', table_name='asset_provider_symbol', schema='ref')
    op.drop_table('asset_provider_symbol', schema='ref')
    op.drop_table('validation_report', schema='quality')
    op.drop_table('missing_candle_gap', schema='quality')
    op.drop_table('live_session', schema='market_live')
    op.drop_index('ix_live_quote_series', table_name='live_quote', schema='market_live')
    op.drop_table('live_quote', schema='market_live')
    op.drop_table('live_candle_buffer', schema='market_live')
    op.drop_table('candle_lineage', schema='market_clean')
    op.drop_table('aggregation_run', schema='market_clean')
    op.drop_index('ix_ingestion_job_status_lookup', table_name='ingestion_job', schema='ingestion')
    op.drop_table('ingestion_job', schema='ingestion')
    op.drop_table('ingestion_checkpoint', schema='ingestion')
    op.drop_index('ix_pair_feature_value_lookup', table_name='pair_feature_value', schema='features')
    op.drop_table('pair_feature_value', schema='features')
    op.drop_table('feature_run', schema='features')
    op.drop_table('configuration_version', schema='config')
    op.drop_table('signal_model', schema='signals')
    op.drop_table('timeframe', schema='ref')
    op.drop_table('provider', schema='ref')
    op.drop_table('market_calendar', schema='ref')
    op.drop_table('asset_cftc_mapping', schema='ref')
    op.drop_index('ix_asset_class_status', table_name='asset', schema='ref')
    op.drop_table('asset', schema='ref')
    op.drop_table('cleaning_run', schema='market_clean')
    op.drop_table('feature_definition', schema='features')
    op.drop_table('audit_event', schema='audit')
    op.execute(sa.schema.DropSchema('config', if_exists=True))
    op.execute(sa.schema.DropSchema('audit', if_exists=True))
    op.execute(sa.schema.DropSchema('signals', if_exists=True))
    op.execute(sa.schema.DropSchema('features', if_exists=True))
    op.execute(sa.schema.DropSchema('quality', if_exists=True))
    op.execute(sa.schema.DropSchema('ingestion', if_exists=True))
    op.execute(sa.schema.DropSchema('market_live', if_exists=True))
    op.execute(sa.schema.DropSchema('market_clean', if_exists=True))
    op.execute(sa.schema.DropSchema('market_raw', if_exists=True))
    op.execute(sa.schema.DropSchema('ref', if_exists=True))
