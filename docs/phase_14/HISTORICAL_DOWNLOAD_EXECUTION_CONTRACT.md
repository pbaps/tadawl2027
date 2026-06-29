# Phase 14 - Historical Download Execution Contract

## Status

Implemented by WO-015 on 2026-06-28.

## Scope

This phase defines provider-neutral execution contract objects used for a future handoff between the Historical Download Orchestrator and Provider Adapters.

It does not implement downloading, provider communication, HTTP, parsing, filesystem storage, PostgreSQL loading, threading, multiprocessing, retries, or trading logic.

## Contract Objects

### DownloadExecutionRequest

Immutable request record containing:

- `job_id`
- `provider`
- `asset_id`
- `canonical_symbol`
- `provider_symbol`
- `timeframe`
- `start_time`
- `end_time`
- `requested_at`
- `contract_version`
- optional metadata

Validation:

- all required identifiers must be non-empty
- all timestamps must be timezone-aware UTC
- `start_time` must be earlier than `end_time`

### DownloadExecutionResult

Immutable result record containing:

- `job_id`
- `provider`
- `status`
- `started_at`
- `completed_at`
- `artifacts`
- `error`
- optional metadata

Validation:

- status must be one of the approved execution statuses
- timestamps must be timezone-aware UTC when present
- `completed_at` must not be earlier than `started_at`
- failed results require an error
- succeeded results must not include an error
- not-started results must not include artifacts

### DownloadArtifactMetadata

Immutable metadata-only representation of future output artifacts.

Fields:

- `artifact_id`
- `artifact_type`
- `format`
- `logical_path`
- `checksum`
- `record_count`
- `created_at`
- optional metadata

This object may describe a logical future path, but it must not create files or write bytes.

### DownloadExecutionError

Immutable provider-neutral error record containing:

- `error_code`
- `message`
- `retryable`
- `provider_error_category`
- `occurred_at`
- optional metadata

## Execution Status Values

- `not_started`
- `running`
- `succeeded`
- `failed`
- `cancelled`
- `partial`

## Provider Error Categories

- `authentication`
- `connection`
- `provider_unavailable`
- `rate_limit`
- `unsupported_asset`
- `unsupported_timeframe`
- `temporary_failure`
- `permanent_failure`
- `data_format`
- `checksum_mismatch`
- `unknown`

## Architecture Boundaries

The execution contract is below the orchestrator and above provider adapters. It carries request/result metadata but does not execute any side effects.

The orchestrator may later create a `DownloadExecutionRequest` after a provider is selected and reserved. A provider adapter may later return a `DownloadExecutionResult`. That behavior remains future work and is not implemented in WO-015.

## Relationship to Existing Architecture

- Aligns with the Market Data Contract by carrying canonical asset, provider symbol, timeframe, and UTC timing fields.
- Aligns with Provider Interface Contract by remaining provider-neutral and adapter-consumable.
- Aligns with ADR-021 by referencing historical download jobs through `job_id`.
- Aligns with ADR-022 by preserving orchestrator/provider separation.

## Validation Summary

WO-015 validation confirms:

- immutable request/result/artifact/error records
- UTC timestamp enforcement
- date-range validation
- result timing validation
- artifact metadata validation
- no filesystem writes
- no provider communication
- no HTTP imports
- no parsing
- no PostgreSQL calls

Full test result after WO-015: `149 passed`.
