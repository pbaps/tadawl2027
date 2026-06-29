# ADR-025: Historical Download Worker Skeleton

## Status

Accepted for WO-017 implementation.

## Context

The project has an approved download foundation consisting of a corrected Job Manager, Orchestrator, Execution Contract, and Artifact Manifest layer. The next architectural implementation step requires a provider-independent worker skeleton that can accept `DownloadExecutionRequest` objects and manage lifecycle transitions without performing real download execution.

## Decision

Implement a provider-independent Historical Download Worker that:

- accepts immutable `DownloadExecutionRequest` objects
- creates immutable `DownloadExecutionContext` records
- manages lifecycle states only
- emits immutable worker events
- produces provider-neutral `DownloadExecutionResult` objects
- avoids provider calls, download execution, IO, parsing, persistence, concurrency, and trading logic

The worker lifecycle is explicitly modeled as:

```text
Idle -> Assigned -> Preparing -> Executing -> Completed / Failed / Cancelled
```

`Completed`, `Failed`, and `Cancelled` are terminal.

## Consequences

- Worker lifecycle can now be tested independently before real execution is introduced.
- Future downloader implementations must integrate behind this lifecycle boundary.
- The worker remains safe for architecture validation because it has no provider runtime dependency and no side-effecting IO.
- Future worker pools, retry scheduling, persistence, and provider execution remain out of scope.

## Stability

Stable
