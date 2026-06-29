# ADR-023 - Download Execution Contract

## Status

Accepted for WO-015 implementation review.

## Context

The Historical Download Orchestrator can select and reserve a provider for a job, but the project still needs a stable, provider-neutral contract for the future boundary where an adapter receives a historical download request and returns execution metadata.

The system must remain contract-first and must not couple orchestration to concrete provider implementations, file formats, storage, parsing, or database loading.

## Decision

Define immutable execution contract objects for:

- `DownloadExecutionRequest`
- `DownloadExecutionResult`
- `DownloadArtifactMetadata`
- `DownloadExecutionError`
- `DownloadExecutionStatus`
- provider-neutral error categories

The contract records metadata only. It does not perform downloads, provider calls, file writes, parsing, retries, persistence, scheduling, or trading logic.

All execution timestamps must be timezone-aware UTC. Request ranges must satisfy `start_time < end_time`. Result timing and status/error consistency must be validated at object construction time.

## Consequences

Future provider adapters can receive a consistent request object and return a consistent result object without forcing orchestrator changes.

Future downloader implementation can remain isolated from orchestration, storage, parsing, and database concerns.

Tests can validate contract immutability and consistency without a provider runtime or database.

## Stability

Stable

The contract shape is stable enough for the next implementation phases. Individual provider-specific error mappings may remain provisional until real adapters are implemented.
