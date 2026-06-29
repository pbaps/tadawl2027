# Phase 3 – PostgreSQL Database Architecture

## Scope

This document defines the PostgreSQL database architecture for the `trading_system` project. It is architecture-only. It does not define SQL, SQLAlchemy ORM models, Alembic migrations, PostgreSQL objects, data ingestion, feature computation, or trading logic.

Approved prior gates:

- Phase 1: PASS
- Phase 2A: PASS WITH MINOR CHANGES
- Phase 2B: PASS WITH MINOR CHANGES

## 1. Schema Architecture

The database is organized into logical schemas to keep responsibilities and dependency boundaries explicit.

| Schema | Responsibility | Depends on |
|---|---|---|
| `ref` | Stable reference metadata for assets, providers, exchanges, calendars, and timeframes | none |
| `market_raw` | Immutable provider-sourced historical observations before cleaning | `ref` |
| `market_clean` | Validated, normalized historical candles and derived bars | `ref`, `market_raw` |
| `market_live` | Short-lived live quote and live candle buffers | `ref` |
| `ingestion` | Job metadata, attempts, checkpoints, and future execution state | `ref` |
| `quality` | Validation reports, missing-candle gaps, duplicate findings, abnormal-price events | `ref`, `market_raw`, `market_clean`, `ingestion` |
| `features` | Statistical feature definitions, runs, values, and diagnostics | `ref`, `market_clean` |
| `signals` | Generated signals, confidence, model versions, and feature lineage | `ref`, `features` |
| `audit` | Append-only audit events | `ref` |
| `config` | Versioned system configuration snapshots and active configuration pointers | `ref`, `audit` |

### Dependency Boundary Rules

- `ref` is the root dependency and must not depend on operational schemas.
- `market_live` must remain isolated from `market_raw` and `market_clean`.
- `features` depend on clean historical data, not raw provider data.
- `signals` depend on feature outputs and reference metadata, not raw provider data.
- `config` may reference audit events for activation history.
- No circular schema dependencies are allowed.

## 2. Entity Design

### Reference Metadata

| Entity | Purpose | Primary Key | Important Fields | Foreign Keys |
|---|---|---|---|---|
| `ref.asset` | Canonical instrument metadata from the approved asset universe | `asset_id` | display name, asset class, base currency, quote currency, status | none |
| `ref.provider` | Provider registry for Dukascopy, MT5, Yahoo Finance, and future providers | `provider_id` | provider name, provider type, capability profile, status | none |
| `ref.asset_provider_symbol` | Provider-specific symbols with effective dating and confidence notes | `asset_provider_symbol_id` | provider symbol, symbol status, effective dates, notes | `asset_id`, `provider_id` |
| `ref.timeframe` | Canonical and derived timeframe catalog | `timeframe_id` | timeframe code, seconds, category, canonical flag, aggregation rule | none |
| `ref.exchange` | Exchange or venue metadata | `exchange_id` | exchange code, display name, timezone, country | `calendar_id` |
| `ref.market_calendar` | Named trading-calendar metadata | `calendar_id` | calendar code, timezone, session-policy status | none |
| `ref.asset_listing` | Optional exchange/listing metadata | `asset_listing_id` | listing symbol, listing status, primary-listing flag | `asset_id`, `exchange_id` |
| `ref.asset_cftc_mapping` | CFTC mapping state without invented commodity codes | `asset_id` | mapping status, commodity code, verification status, notes | `asset_id` |

### Historical Raw Market Data

| Entity | Purpose | Primary Key | Important Fields | Foreign Keys |
|---|---|---|---|---|
| `market_raw.raw_candle` | Immutable raw OHLCV bars as delivered by providers | `raw_candle_id` | asset, provider, timeframe, observed time, OHLCV, payload hash | `asset_id`, `provider_id`, `timeframe_id`, `ingestion_job_id` |
| `market_raw.raw_tick` | Optional immutable tick-level provider observations | `raw_tick_id` | asset, provider, observed time, bid, ask, last, volume | `asset_id`, `provider_id`, `ingestion_job_id` |

### Historical Clean Market Data

| Entity | Purpose | Primary Key | Important Fields | Foreign Keys |
|---|---|---|---|---|
| `market_clean.clean_candle` | Validated analysis-ready OHLCV bars | `clean_candle_id` | asset, timeframe, candle time, OHLCV, quality status | `asset_id`, `timeframe_id`, `source_lineage_id` |
| `market_clean.derived_candle` | Higher-timeframe candles aggregated from clean canonical data | `derived_candle_id` | asset, timeframe, candle time, OHLCV, completeness ratio | `asset_id`, `timeframe_id`, `aggregation_run_id` |
| `market_clean.candle_lineage` | Link from clean data back to raw observations and cleaning rules | `source_lineage_id` | raw source count, cleaning run, provider priority used | `cleaning_run_id` |
| `market_clean.cleaning_run` | Batch metadata for cleaning operations | `cleaning_run_id` | started, completed, ruleset version, status | none |
| `market_clean.aggregation_run` | Batch metadata for deriving higher timeframes | `aggregation_run_id` | source timeframe, target timeframe, calendar policy version | `source_timeframe_id`, `target_timeframe_id` |

### Live Data

| Entity | Purpose | Primary Key | Important Fields | Foreign Keys |
|---|---|---|---|---|
| `market_live.live_quote` | Latest or recent live quote snapshots | `live_quote_id` | asset, provider, observed time, bid, ask, last, received time | `asset_id`, `provider_id` |
| `market_live.live_candle_buffer` | Transient in-progress live candles | `live_candle_buffer_id` | asset, provider, timeframe, candle time, OHLCV, state | `asset_id`, `provider_id`, `timeframe_id` |
| `market_live.live_session` | Provider stream/session heartbeat metadata | `live_session_id` | provider, started, ended, status, heartbeat | `provider_id` |

### Ingestion

| Entity | Purpose | Primary Key | Important Fields | Foreign Keys |
|---|---|---|---|---|
| `ingestion.ingestion_job` | Planned or executed ingestion unit metadata | `ingestion_job_id` | provider, asset, timeframe, range, status, priority | `provider_id`, `asset_id`, `timeframe_id` |
| `ingestion.ingestion_attempt` | Attempt-level retry and error metadata | `ingestion_attempt_id` | job, attempt number, started, completed, status, error class | `ingestion_job_id` |
| `ingestion.ingestion_checkpoint` | Provider/asset/timeframe resumability state | `ingestion_checkpoint_id` | provider, asset, timeframe, last successful observation | `provider_id`, `asset_id`, `timeframe_id` |

### Data Quality

| Entity | Purpose | Primary Key | Important Fields | Foreign Keys |
|---|---|---|---|---|
| `quality.validation_report` | Summary validation result for a scope and time range | `validation_report_id` | scope, asset, timeframe, started, completed, status, summary | `asset_id`, `timeframe_id` |
| `quality.data_quality_event` | Atomic issue such as missing candle, duplicate, abnormal price | `data_quality_event_id` | event type, severity, asset, provider, timeframe, observed time | `validation_report_id`, `asset_id`, `provider_id`, `timeframe_id` |
| `quality.missing_candle_gap` | Normalized contiguous missing-candle intervals | `missing_candle_gap_id` | gap start, gap end, expected count, missing count, resolution status | `asset_id`, `timeframe_id`, `provider_id` |

### Statistical Features

| Entity | Purpose | Primary Key | Important Fields | Foreign Keys |
|---|---|---|---|---|
| `features.feature_definition` | Versioned feature definition metadata | `feature_definition_id` | feature name, family, parameters, version, output type | none |
| `features.feature_run` | Feature computation run metadata | `feature_run_id` | feature definition, source timeframe, date range, status | `feature_definition_id`, `source_timeframe_id` |
| `features.feature_value` | Single-asset time-indexed feature values | `feature_value_id` | asset, timeframe, feature, feature time, numeric/json value | `asset_id`, `timeframe_id`, `feature_definition_id`, `feature_run_id` |
| `features.pair_feature_value` | Pairwise feature values for correlations and lead-lag outputs | `pair_feature_value_id` | left asset, right asset, timeframe, feature, value | `asset_id_left`, `asset_id_right`, `timeframe_id`, `feature_definition_id` |
| `features.stationarity_diagnostic` | Dedicated stationarity test outputs | `stationarity_diagnostic_id` | method, statistic, p-value, conclusion | `asset_id`, `timeframe_id`, `feature_run_id` |

### Trading Signals

| Entity | Purpose | Primary Key | Important Fields | Foreign Keys |
|---|---|---|---|---|
| `signals.signal_model` | Versioned signal/model definition metadata | `signal_model_id` | model name, version, family, parameters, status | none |
| `signals.signal_run` | Signal generation run metadata | `signal_run_id` | model, date range, started, status | `signal_model_id` |
| `signals.generated_signal` | Generated signals with confidence and timestamp | `generated_signal_id` | asset, timeframe, signal time, direction, strength, confidence, horizon | `asset_id`, `timeframe_id`, `signal_model_id`, `signal_run_id` |
| `signals.signal_feature_reference` | Lineage from signals to feature values | `signal_feature_reference_id` | generated signal, feature definition, feature value, contribution weight | `generated_signal_id`, `feature_definition_id`, `feature_value_id` |

### Audit and Configuration

| Entity | Purpose | Primary Key | Important Fields | Foreign Keys |
|---|---|---|---|---|
| `audit.audit_event` | Append-only audit event stream | `audit_event_id` | event time, actor, event type, entity reference, hashes, details | none |
| `config.configuration_version` | Immutable configuration snapshots | `configuration_version_id` | domain, version label, content hash, creator, activation status | `audit_event_id` |
| `config.active_configuration` | Active configuration pointer by domain | `active_configuration_id` | config domain, activated at, activated by | `configuration_version_id` |

## 3. Historical Market Data Strategy

### Raw Candles

Raw candles preserve provider-original records. They exist for reproducibility, re-cleaning, provider comparison, auditability, and future rule changes. Raw data should be immutable at the observation level; correction state should be represented through metadata or quality events rather than destructive edits.

### Clean Candles

Clean candles are normalized, validated, analysis-ready bars. They resolve provider symbols to canonical assets, align timestamps, apply quality states, record source lineage, and become the primary source for analytics and feature generation.

### Derived Candles

Derived candles are higher-timeframe bars generated from clean canonical data. The canonical source remains `1m` clean candles. Derived timeframes include `5m`, `15m`, `1h`, `4h`, `1d`, `1w`, and `1mo`. Daily, weekly, and monthly aggregation must later use a formal session/calendar policy.

## 4. Live Data Strategy

Live data belongs in `market_live` only. It does not directly mutate `market_raw` or `market_clean`.

Live data is represented as:

- quote snapshots,
- live candle buffers,
- live session/heartbeat metadata.

A future ingestion workflow may promote accepted live buffers into historical raw records, but only through controlled ingestion and validation boundaries.

## 5. Feature Storage Strategy

Feature storage supports:

- returns,
- rolling statistics,
- lead-lag features,
- correlations,
- z-scores,
- stationarity diagnostics.

The design separates feature definitions from feature runs and feature values. Single-asset outputs use `features.feature_value`. Pairwise outputs such as correlations and lead-lag metrics use `features.pair_feature_value`. Stationarity outputs use `features.stationarity_diagnostic` because they include method-specific diagnostics such as test statistic, p-value, and conclusion.

## 6. Signal Storage Strategy

Signal storage separates model definitions, signal runs, generated signals, and feature lineage.

Each generated signal records:

- asset,
- timeframe,
- signal timestamp,
- direction,
- strength,
- confidence,
- horizon,
- model version,
- signal run.

Feature references are stored separately so signal generation can be audited without duplicating feature values inside signal records.

## 7. Data Quality Architecture

Data quality is modeled at two levels:

1. `quality.validation_report` for summary-level validation status.
2. `quality.data_quality_event` and `quality.missing_candle_gap` for granular issues.

Supported issue types include:

- missing candles,
- duplicate observations,
- abnormal prices,
- invalid OHLC relationships,
- provider timestamp drift,
- schema drift,
- incomplete derived bars.

## 8. Indexing Strategy

Recommended primary indexes:

- every primary key in every entity.

Recommended secondary indexes:

- `ref.asset(asset_class, status)` for asset filtering,
- `ref.asset_provider_symbol(provider_id, provider_symbol)` for symbol lookup,
- `ingestion.ingestion_job(status, provider_id, asset_id, timeframe_id)` for job scheduling,
- `quality.data_quality_event(asset_id, timeframe_id, observed_at, severity)` for issue investigation,
- `features.feature_value(feature_definition_id, asset_id, timeframe_id, feature_time)` for feature retrieval,
- `signals.generated_signal(asset_id, timeframe_id, signal_time, signal_model_id)` for signal analysis.

Recommended composite indexes:

| Entity | Composite Key | Reason |
|---|---|---|
| `market_raw.raw_candle` | asset, provider, timeframe, observed time | provider-specific retrieval and duplicate detection |
| `market_clean.clean_candle` | asset, timeframe, candle time | primary historical analytical access pattern |
| `market_clean.derived_candle` | asset, timeframe, candle time | higher-timeframe retrieval |
| `market_live.live_quote` | asset, provider, observed time | latest quote retrieval and monitoring |

## 9. Partitioning Strategy

Large time-series tables should be partitioned by time. Candidate large tables:

- `market_raw.raw_candle`,
- `market_raw.raw_tick`,
- `market_clean.clean_candle`,
- `market_clean.derived_candle`,
- `features.feature_value`,
- `features.pair_feature_value`,
- `signals.generated_signal`,
- `audit.audit_event`.

Recommended granularity:

| Data Type | Granularity |
|---|---|
| 1m raw candles | monthly |
| raw ticks | daily or weekly |
| clean candles | monthly |
| derived candles | yearly or monthly depending on timeframe |
| feature values | monthly |
| generated signals | monthly |
| audit events | monthly or quarterly |

Expected benefits:

- bounded index size,
- faster time-window scans,
- easier archival,
- easier retention management,
- improved parallel loading and maintenance in later phases.

## 10. Retention Strategy

| Data | Retention Policy |
|---|---|
| Raw data | Retain indefinitely for approved core assets when storage permits; otherwise tier old raw data to cold storage after policy approval |
| Clean data | Retain indefinitely as the analytical source of truth |
| Derived data | Retain indefinitely or regenerate from clean canonical data if storage pressure requires |
| Live data | Retain short operational windows only unless promoted through historical ingestion |
| Audit logs | Retain long term with append-only semantics |
| Operational logs | Retain shorter windows, with summaries preserved in validation and audit records |

## 11. Future Scalability

The architecture supports:

- billions of candles through time partitioning and composite time-series indexes,
- additional providers through `ref.provider` and `ref.asset_provider_symbol`,
- additional asset classes through reference metadata and configuration-driven validation,
- additional exchanges through `ref.exchange`, `ref.market_calendar`, and `ref.asset_listing`,
- distributed ingestion through `ingestion.ingestion_job`, `ingestion.ingestion_attempt`, and `ingestion.ingestion_checkpoint`,
- reproducible analytics through clean-data lineage and feature-run metadata.

## Validation Summary

The static validation checks confirm:

- no circular schema dependencies,
- required logical domains are present,
- entity foreign-key references point to known entities,
- historical and live data remain separated,
- feature families cover Phase 3 scope,
- partitioning is time-based for large datasets,
- implementation artifacts remain forbidden.

## Open Questions

- What exact session/calendar policy should govern weekly and monthly aggregation?
- Which PostgreSQL extension strategy, if any, should be approved in a later implementation phase?
- What retention thresholds should apply when raw tick data becomes large?
- Should pairwise feature storage be limited to approved asset pairs to control growth?
- Should audit logs be stored in the primary database indefinitely or archived into external immutable storage?

## Recommended Next Phase

Recommended next phase: a database implementation work order that converts the approved architecture into actual schema artifacts. That future phase should explicitly authorize SQL, ORM models, migrations, and PostgreSQL-specific implementation if desired.

## CO-004 Refinements

### Anti Look-Ahead Architecture

Feature and signal entities now explicitly include anti look-ahead fields:

| Field | Responsibility |
|---|---|
| `as_of_time` | Logical market or decision time represented by the value. It identifies what point in time the feature or signal claims to describe. |
| `data_cutoff_time` | Latest source observation timestamp allowed as input. It prevents feature or signal generation from using observations later than the permitted cutoff. |
| `available_at` | Earliest timestamp when the value may be consumed by downstream decision logic after data delivery, cleaning, aggregation, and computation latency. |

Architectural rules:

- Feature and signal generation must be evaluated using `available_at`, not write time.
- Signals must reference only feature values that were available no later than the signal availability time.
- Backtesting must consume records according to decision-time availability.
- `data_cutoff_time` must make the source data boundary auditable for every generated value.

### Feature Lineage Refinement

`signals.signal_feature_reference` now supports lineage to both:

- `features.feature_value` for single-asset feature inputs.
- `features.pair_feature_value` for pairwise features such as correlations, spreads, and lead-lag diagnostics.

This preserves reproducibility by allowing each signal to identify the exact feature records, feature definitions, model version, signal run, and availability timestamps used during generation.

### Retention Ownership

Retention is now ownership-based by logical domain. Each major domain defines:

- the accountable owner,
- the retention responsibility,
- a future configurable retention policy dimension.

No implementation thresholds are defined in this phase. Future retention values should be configured by domain, asset class, provider, timeframe, severity, model dependency, compliance need, and storage tier where applicable.

### CO-004 Validation

The validation layer now checks that:

- anti look-ahead fields are documented and placed on required feature/signal entities,
- signal feature lineage supports both single-asset and pairwise feature values,
- retention ownership policies exist for major logical domains,
- schema dependency cycles remain rejected,
- historical/live separation remains preserved.
