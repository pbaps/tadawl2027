# Phase 5 – Historical Data Pipeline Architecture

## Status

WO-006 completed for Project Manager review.

This document is architecture-only. It does not implement downloaders, provider APIs, CSV parsing, Parquet parsing, database loading, PostgreSQL connections, feature engineering, signal generation, or trading logic.

## Objectives

The historical data pipeline architecture must support Dukascopy, MetaTrader 5, Yahoo Finance, and future providers while prioritizing:

- reproducibility;
- idempotency;
- scalability;
- auditability;
- recoverability;
- provider independence.

## Scope Boundaries

Included:

- provider adapter responsibilities;
- workflow and job lifecycle design;
- local raw and staging storage strategy;
- validation and sanitization stages;
- retry, recovery, idempotency, error, observability, and audit design;
- future parallel/distributed execution strategy.

Excluded:

- actual provider connectivity;
- API clients;
- HTTP requests;
- CSV or Parquet parsing implementation;
- database inserts, COPY, UPSERT, or runtime PostgreSQL connections;
- feature computation, signal generation, and trading logic.

## 1. Provider Adapter Architecture

Provider adapters are architectural boundaries between provider-specific access rules and the provider-independent pipeline workflow.

### Adapter Contract

Each future provider adapter must expose capabilities through configuration and metadata rather than hardcoded pipeline branches.

Required conceptual responsibilities:

| Responsibility | Description |
|---|---|
| Provider identity | Identifies the provider using approved provider metadata. |
| Symbol translation | Maps canonical `asset_id` to provider symbol when available. |
| Capability declaration | Reports supported asset classes, timeframes, historical depth, authentication requirements, and rate-limit constraints from configuration. |
| Request planning | Converts canonical data requests into provider-specific request plans without executing them in this phase. |
| Raw response classification | Declares the expected raw file type and metadata envelope for future archival. |
| Error normalization | Maps provider-specific failures into the approved error taxonomy. |

### Provider Independence Rules

- Pipeline orchestration must depend on adapter contracts, not provider implementation classes.
- Provider-specific quirks must remain inside adapter-specific modules in future implementation phases.
- Adding a new provider must require configuration plus a new adapter, not database redesign or workflow redesign.
- Provider selection must respect the approved source priority policy from Phase 2A/2B.

## 2. Historical Download Workflow

The workflow is designed as a sequence of auditable stages. The current phase documents the stages only.

```text
Asset universe + source priority
        ↓
Request planning
        ↓
Download job creation
        ↓
Provider adapter execution boundary
        ↓
Raw archive persistence
        ↓
Raw manifest registration
        ↓
Validation pipeline
        ↓
Sanitization pipeline
        ↓
Processed/staging Parquet persistence
        ↓
Quality report publication
        ↓
Database load boundary for a future phase
```

### Workflow Principles

- Raw downloads are archived before any transformation.
- Processed/staging files must be reproducible from raw archive files plus deterministic transformation metadata.
- Validation and sanitization are separate stages.
- Database loading is a later workflow boundary and is not implemented in WO-006.

## 3. Download Job Lifecycle

Download jobs are designed to be tracked through the approved `ingestion` and `audit` domains in future implementation.

### States

| State | Meaning |
|---|---|
| `planned` | Work item is derived from asset/provider/timeframe/date-range policy but has not started. |
| `queued` | Work item is ready for execution by a future executor. |
| `running` | Future executor is actively processing the job. |
| `raw_archived` | Raw provider output has been stored with manifest metadata. |
| `validated` | Raw archive has passed structural and completeness validation. |
| `sanitized` | Processed/staging representation has been produced. |
| `ready_for_load` | Output is ready for a future database loader boundary. |
| `completed` | Future downstream load/registration has completed successfully. |
| `retry_pending` | Failure is retryable and waiting for retry policy. |
| `failed_terminal` | Failure is non-retryable or retry budget exhausted. |
| `cancelled` | Job was intentionally stopped before completion. |

### Lifecycle Metadata

Each future job record should preserve:

- job identity;
- provider identity;
- asset identity;
- requested timeframe;
- requested date range;
- canonical request hash;
- current state;
- attempt count;
- idempotency key;
- raw archive manifest reference;
- processed/staging manifest reference;
- quality report reference;
- audit correlation ID.

## 4. Local File Storage Strategy

Local storage is a deterministic staging area, not the final system of record for clean analytical data.

### Root Layout

```text
data/
├── raw_archive/
│   └── provider=<provider>/asset_id=<asset_id>/timeframe=<timeframe>/year=<yyyy>/month=<mm>/...
├── staging/
│   └── provider=<provider>/asset_id=<asset_id>/timeframe=<timeframe>/stage=<stage>/year=<yyyy>/month=<mm>/...
├── manifests/
│   └── provider=<provider>/asset_id=<asset_id>/timeframe=<timeframe>/...
├── quality_reports/
│   └── provider=<provider>/asset_id=<asset_id>/timeframe=<timeframe>/...
└── quarantine/
    └── provider=<provider>/asset_id=<asset_id>/timeframe=<timeframe>/...
```

### Naming Rules

- Paths must be derived from canonical provider, asset, timeframe, and date-range metadata.
- File names must include deterministic request hashes or content hashes.
- Manifests must record the original request, response metadata, content hash, and pipeline stage.
- Quarantined files must remain linked to the failed job and quality report.

## 5. CSV Raw Archive Strategy

CSV or CSV-like provider exports are treated as immutable raw archive artifacts.

Rules:

- Raw files are write-once from the pipeline perspective.
- Raw files preserve provider-native column names, ordering, and formatting when possible.
- Raw files are never overwritten by sanitized data.
- A manifest records retrieval metadata, provider metadata, checksum, byte size, and request identity.
- Any later correction creates a new raw artifact version rather than mutating the original.

## 6. Parquet Processed/Staging Strategy

Parquet is the preferred future staging format for validated and sanitized intermediate data because it supports columnar access, partition pruning, compression, and reproducible analytical processing.

Architecture rules:

- Staging Parquet is derived from raw archive artifacts.
- Staging Parquet must include lineage to raw manifest IDs.
- Partitioning should align with provider, asset, timeframe, and time range.
- Staging files are not a replacement for the approved PostgreSQL clean-data schemas.
- Staging output should be safe to regenerate from raw archive plus transformation metadata.

## 7. Validation Pipeline

Validation checks raw provider output before sanitization.

Validation categories:

| Category | Purpose |
|---|---|
| Schema validation | Confirms required raw fields are present according to provider profile. |
| Time range validation | Confirms returned data overlaps the requested interval. |
| Time ordering validation | Detects unsorted or duplicated timestamps. |
| Completeness validation | Detects missing expected candles based on session/calendar rules. |
| Price validation | Flags negative, zero, or abnormal OHLC values where invalid. |
| Volume validation | Flags missing or abnormal volume where applicable. |
| Provider metadata validation | Confirms provider, asset, symbol, and timeframe metadata are consistent. |
| Checksum validation | Confirms file integrity and reproducibility. |

Validation emits quality reports and either promotes the artifact to sanitization or quarantine.

## 8. Sanitization Pipeline

Sanitization converts validated raw data into canonical staging format without changing the immutable raw archive.

Sanitization responsibilities:

- normalize timestamp representation to UTC;
- normalize OHLCV field names;
- preserve provider-specific metadata in sidecar metadata where needed;
- enforce canonical asset/timeframe identifiers;
- mark records with `available_at`, `as_of_time`, and `data_cutoff_time` when future data products cross into feature/signal boundaries;
- record transformation version and deterministic input/output hashes.

Sanitization must not perform feature computation, signal generation, or trading decisions.

## 9. Retry and Recovery Strategy

Retry and recovery are designed around idempotent job execution.

### Retry Categories

| Category | Retry Behavior |
|---|---|
| Transient provider failure | Retry with bounded backoff in future implementation. |
| Rate limit | Retry according to provider policy and configured delay. |
| Authentication failure | Terminal until credentials/configuration are corrected. |
| Invalid request | Terminal until request planning or asset/provider mapping is corrected. |
| Corrupt raw artifact | Quarantine and retry retrieval if retryable. |
| Validation failure | Quarantine with quality report; retry only if failure source is provider/transient. |
| Storage failure | Retry if filesystem/object-store issue is transient. |

### Recovery Rules

- Recovery starts from the last durable stage.
- Raw archive artifacts are reused when the same idempotency key and checksum already exist.
- Failed jobs must preserve attempt history and error classification.
- Manual recovery should be possible by re-queuing a job with the same request identity.

## 10. Idempotency Strategy

Idempotency prevents duplicate work and inconsistent outputs.

### Idempotency Key Inputs

A future idempotency key should be derived from:

- provider ID;
- asset ID;
- provider symbol;
- timeframe;
- requested start time;
- requested end time;
- adjusted request parameters;
- provider capability profile version;
- pipeline transformation version.

### Idempotency Rules

- The same request identity must resolve to the same planned artifact locations.
- Existing matching raw artifacts should be reused rather than downloaded again unless a forced refresh is explicitly approved.
- Forced refresh must create a new artifact version and preserve the prior version.
- Downstream staging output must be regenerated only when inputs or transformation version changes.

## 11. Error Taxonomy

Errors are normalized so audit, metrics, and recovery behavior can be provider-independent.

| Error Class | Description | Default Recoverability |
|---|---|---|
| `provider_unavailable` | Provider endpoint/platform unavailable. | Retryable |
| `provider_rate_limited` | Provider throttling or rate limit event. | Retryable |
| `provider_auth_failed` | Credentials, terminal/session, or permission failure. | Terminal until fixed |
| `symbol_unavailable` | Provider does not support requested symbol. | Terminal or configuration correction |
| `timeframe_unavailable` | Provider does not support requested timeframe. | Terminal or fallback provider |
| `date_range_unavailable` | Requested history exceeds provider depth. | Partial/fallback |
| `invalid_request` | Request planning produced invalid provider request. | Terminal until corrected |
| `raw_artifact_corrupt` | Stored raw artifact failed integrity checks. | Quarantine/retry |
| `validation_failed` | Raw content failed quality validation. | Quarantine/review |
| `sanitization_failed` | Canonical transformation failed. | Review/retry after fix |
| `storage_failed` | Local/object storage failure. | Retryable if transient |
| `unknown_error` | Unclassified error requiring triage. | Review |

## 12. Observability and Audit Strategy

The pipeline must emit durable audit and observability metadata for every major stage.

Required signals:

- job state transitions;
- provider request identity;
- artifact paths and checksums;
- validation results;
- sanitization results;
- retry attempts;
- normalized error classification;
- correlation IDs across planning, download, validation, sanitization, and future loading;
- timing metrics for future performance monitoring.

Audit events should map to the approved `audit` and `ingestion` domains without requiring schema redesign.

## 13. Future Parallel/Distributed Execution Strategy

The architecture supports future parallelism without implementing it in WO-006.

Principles:

- Jobs are independent by provider, asset, timeframe, and date partition.
- Idempotency keys prevent duplicate processing across workers.
- Durable job state allows work stealing and recovery in future distributed execution.
- Provider rate-limit policies must be enforced centrally or through provider-scoped scheduling in future implementation.
- Artifacts and manifests must be safe for concurrent readers.
- Distributed execution must preserve deterministic outputs and auditability.

## Dependency Boundaries

```text
ref/config architecture
        ↓
ingestion planning
        ↓
provider adapter boundary
        ↓
raw archive
        ↓
validation
        ↓
sanitization
        ↓
staging/quality reports
        ↓
future database loader boundary
```

No feature, signal, or trading dependency is introduced in this phase.

## Validation Summary

WO-006 validates that:

- the architecture is provider-independent;
- raw archive and staging outputs are separated;
- validation and sanitization are separate stages;
- retry, recovery, idempotency, observability, and error taxonomy are documented;
- no approved database schema, SQLAlchemy model, Alembic migration, application code, or tests were modified;
- existing test suite remains synchronized.
