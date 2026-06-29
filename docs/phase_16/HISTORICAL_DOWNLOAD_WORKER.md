# Phase 16 - Historical Download Worker Skeleton

## Status

Implemented by WO-017 on 2026-06-28.

## Scope

The Historical Download Worker is a provider-independent lifecycle skeleton for future processing of `DownloadExecutionRequest` objects. It manages assignment, preparation, execution-state transitions, terminal results, and immutable worker events.

This phase intentionally does **not** implement:

- download execution
- provider runtime calls
- HTTP communication
- filesystem reads or writes
- archive writing
- CSV or Parquet parsing
- PostgreSQL loading
- threading or multiprocessing
- trading logic

## Components

| Component | Responsibility |
|---|---|
| `worker.py` | Worker lifecycle skeleton and immutable execution context. |
| `worker_state.py` | Worker state enumeration and transition validation. |
| `worker_events.py` | Immutable worker lifecycle event records. |

## Worker Lifecycle

The official worker lifecycle is:

```text
Idle -> Assigned -> Preparing -> Executing -> Completed
                         |          |
                         |          -> Failed
                         |          -> Cancelled
                         -> Failed
                         -> Cancelled
Assigned -> Cancelled
```

Terminal states are:

- `Completed`
- `Failed`
- `Cancelled`

Terminal states cannot transition to any other state.

## Execution Context

`DownloadExecutionContext` is immutable and contains:

- `worker_id`
- `job_id`
- `provider`
- `execution_request`
- `assigned_at`
- `state`
- optional metadata

The context validates that the request `job_id` and `provider` match the context.

## Result Production

The worker can produce provider-neutral `DownloadExecutionResult` objects for lifecycle outcomes only:

- `not_started`
- `succeeded`
- `failed`
- `cancelled`

It does not produce artifact files and does not call providers.


### Result Timestamp Semantics

For WO-017, `started_at` in worker-produced `DownloadExecutionResult` objects is a lifecycle timestamp derived from the immutable execution context assignment time. It marks when the worker accepted responsibility for the request in the skeleton lifecycle. It does **not** indicate provider execution, network activity, file creation, or a real download start.

### Future Consideration: WorkerPreparing

A distinct `WorkerPreparing` event may be introduced in a future approved phase if the execution bridge requires explicit preparation observability. It is not part of the current WO-017 scope and is not emitted by the worker skeleton.

## Event Model

Worker events are immutable records only. No event bus is implemented.

Supported events:

- `WorkerAssigned`
- `WorkerStarted`
- `WorkerCompleted`
- `WorkerFailed`
- `WorkerCancelled`

## Validation

WO-017 validates:

- legal lifecycle transitions
- terminal-state protection
- immutable execution context
- event emission
- UTC timestamps
- no provider execution
- no filesystem IO
- no forbidden runtime integrations

## Test Result

Current test result after WO-017:

```text
170 passed
```
