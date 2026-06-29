# Phase 12 - Historical Download Job Manager

## Scope

WO-013 implements the provider-independent historical download job manager only.
It does not download data and does not communicate with any provider.

## Responsibilities

The job manager owns:

- immutable historical download job descriptors;
- lifecycle state validation;
- in-memory priority queue ordering;
- orchestration operations for create, enqueue, dequeue, cancel, retry, complete, and fail;
- immutable lifecycle event records.

The job manager does not own:

- provider adapters;
- network communication;
- historical data download execution;
- CSV or Parquet parsing;
- database loading;
- persistence;
- scheduling, timers, workers, threading, or multiprocessing;
- feature computation, signal generation, or trading logic.

## Job Model

`HistoricalDownloadJob` is immutable and contains:

- `job_id`
- `provider`
- `asset`
- `timeframe`
- `start_time`
- `end_time`
- `priority`
- `state`
- `created_at`
- `attempt`
- `max_attempts`
- optional metadata

All datetime fields must be timezone-aware UTC.

## State Machine

The official states are:

- `pending`
- `queued`
- `running`
- `completed`
- `failed`
- `cancelled`

Legal transitions:

| From | To |
|---|---|
| pending | queued, cancelled |
| queued | running, cancelled |
| running | completed, failed, cancelled |
| failed | queued, cancelled |
| completed | terminal |
| cancelled | terminal |

Illegal transitions are rejected.

## Queue Strategy

`InMemoryJobQueue` is a deterministic in-memory priority queue.
Lower numeric priority values are dequeued before higher values. Equal priorities
preserve enqueue order.

No distributed execution, scheduling, timers, threads, or workers are included.

## Manager Operations

`HistoricalDownloadJobManager` supports:

- `create_job`
- `enqueue`
- `dequeue`
- `cancel`
- `retry`
- `complete`
- `fail`

The manager stores jobs in memory only. It emits immutable lifecycle event
records but does not publish them to an event bus.

## Job Events

Implemented event types:

- `JobCreated`
- `JobQueued`
- `JobStarted`
- `JobCompleted`
- `JobFailed`
- `JobCancelled`

Events are immutable records for auditability and future integration.

## Design Boundaries

The implementation is intentionally provider-independent. It has no knowledge of
Dukascopy, MetaTrader 5, Yahoo Finance, HTTP, file formats, or database storage.
Future phases may attach execution workers to this lifecycle, but the state
machine remains the source of truth for lifecycle validity.

## Validation Summary

The WO-013 test suite validates:

- valid lifecycle transitions;
- invalid lifecycle transitions;
- immutable jobs;
- UTC timestamp validation;
- queue ordering;
- retry behavior;
- cancellation behavior;
- absence of provider interaction operations on the manager;
- absence of forbidden runtime imports in the download package.


## CO-013 Lifecycle Correction

The job manager treats `_jobs` as the canonical lifecycle state store. Queue
entries are snapshots and may become stale after cancellation or other state
changes. `dequeue()` must skip any queued snapshot whose current canonical job
state is not exactly `queued`.

This prevents the invalid sequence:

1. job created;
2. job enqueued;
3. job cancelled;
4. stale queue snapshot dequeued and started.

A job that emits `JobCancelled` must never later emit `JobStarted` for the same
job through stale queue behavior.
