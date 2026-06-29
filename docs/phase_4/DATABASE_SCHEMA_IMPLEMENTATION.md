# Phase 4 - Database Schema Implementation

## Scope

This phase implements the approved Phase 3 / CO-004 database architecture as SQLAlchemy 2.x declarative metadata and an Alembic initial migration.

Implemented only:

- SQLAlchemy declarative models
- metadata registration
- PostgreSQL schema names
- constraints
- relationships
- indexes
- enum definitions
- timestamp columns
- Alembic initial migration
- metadata validation tests

Not implemented:

- data ingestion
- provider integrations
- trading logic
- feature calculations
- signal generation
- seed data
- live database connections in tests

## Implemented Schemas

The following logical schemas are implemented:

| Schema | Responsibility |
|---|---|
| `ref` | Assets, providers, exchanges, calendars, timeframes, listings, CFTC mappings |
| `market_raw` | Provider-original raw candles and ticks |
| `market_clean` | Cleaned canonical candles, derived candles, cleaning/aggregation runs, lineage |
| `market_live` | Isolated live quote/session/buffer storage |
| `ingestion` | Jobs, attempts, checkpoints |
| `quality` | Validation reports, quality events, missing candle gaps |
| `features` | Feature definitions, runs, values, pairwise values, stationarity diagnostics |
| `signals` | Signal models, runs, generated signals, feature lineage references |
| `audit` | Append-only audit events |
| `config` | Immutable configuration versions and active pointers |

## Implemented Entities

Total implemented entities: **36**.

### Reference

- `ref.asset`
- `ref.provider`
- `ref.asset_provider_symbol`
- `ref.timeframe`
- `ref.exchange`
- `ref.market_calendar`
- `ref.asset_listing`
- `ref.asset_cftc_mapping`

### Market Raw

- `market_raw.raw_candle`
- `market_raw.raw_tick`

### Market Clean

- `market_clean.clean_candle`
- `market_clean.derived_candle`
- `market_clean.candle_lineage`
- `market_clean.cleaning_run`
- `market_clean.aggregation_run`

### Market Live

- `market_live.live_quote`
- `market_live.live_candle_buffer`
- `market_live.live_session`

### Ingestion

- `ingestion.ingestion_job`
- `ingestion.ingestion_attempt`
- `ingestion.ingestion_checkpoint`

### Quality

- `quality.validation_report`
- `quality.data_quality_event`
- `quality.missing_candle_gap`

### Features

- `features.feature_definition`
- `features.feature_run`
- `features.feature_value`
- `features.pair_feature_value`
- `features.stationarity_diagnostic`

### Signals

- `signals.signal_model`
- `signals.signal_run`
- `signals.generated_signal`
- `signals.signal_feature_reference`

### Audit / Config

- `audit.audit_event`
- `config.configuration_version`
- `config.active_configuration`

## Anti Look-Ahead Implementation

The approved anti look-ahead fields are implemented only where approved by the architecture:

- `available_at`
- `as_of_time`
- `data_cutoff_time`

Implemented on:

- `features.feature_run`
- `features.feature_value`
- `features.pair_feature_value`
- `features.stationarity_diagnostic`
- `signals.signal_run`
- `signals.generated_signal`

Check constraints enforce the architectural timing invariants at metadata level:

- `available_at >= as_of_time`
- `data_cutoff_time <= as_of_time`

## Feature Lineage Implementation

`signals.signal_feature_reference` implements lineage to both approved feature value targets:

- `features.feature_value`
- `features.pair_feature_value`

It includes constraints ensuring that a lineage row references exactly one feature target type.

## Alembic

Initial migration:

- `alembic/versions/0001_initial_schema.py`

The migration creates the approved schemas and all registered SQLAlchemy metadata tables. Downgrade drops the same metadata tables and schemas in reverse order.

## Validation

Tests validate:

- metadata registration
- schema names
- entity count
- table creation DDL compilation for PostgreSQL dialect
- foreign key target resolution
- historical/live separation
- unique constraints
- indexes
- enum validity
- timezone-aware timestamp columns
- anti look-ahead columns and constraints
- feature lineage references
- Alembic initial migration registration
- PostgreSQL dialect configuration

## Assumptions

- Phase 4 follows the approved architecture without adding or removing logical entities.
- Primary identifiers are implemented as string IDs to remain compatible with externally meaningful asset/provider/configuration identifiers.
- Tests inspect metadata and compile PostgreSQL DDL without connecting to a database.
- No seed data is included.

## Risks and Technical Debt

- Column precision and length may require tuning after real market data profiling.
- Migration currently relies on registered SQLAlchemy metadata to create/drop all tables; future production migration style may require explicit operation-by-operation revisions.
- Partitioning is not implemented in this phase and should be addressed in a dedicated PostgreSQL physical design phase.
- Retention policies remain architectural and are not enforced by database jobs or partitions yet.


## CO-005 Corrections

CO-005 resolves the blocking AO-005 findings without changing Phase 4 scope.

### Explicit Alembic Migration

The initial migration is now deterministic and reviewable. It defines schemas, tables, constraints, indexes, and downgrade operations with explicit Alembic operations. The migration no longer delegates schema creation or teardown to SQLAlchemy metadata-level helpers.

### Signal Feature Lineage

`signals.signal_feature_reference` now supports reproducible signal lineage for either single-asset features or pairwise features:

- `feature_value_id` is nullable.
- `pair_feature_value_id` is nullable.
- `exactly_one_feature_lineage_target` enforces that exactly one lineage target is present.

This allows a generated signal to reference either `features.feature_value` or `features.pair_feature_value`, but never both and never neither.

### Validation Added

- Migration quality checks reject metadata-level create/drop helpers.
- Lineage checks validate nullable rules and exactly-one reference semantics at metadata level.
- Existing metadata, schema, FK, index, enum, timestamp, and anti look-ahead validations remain active.

### Test Result

`69 passed`
