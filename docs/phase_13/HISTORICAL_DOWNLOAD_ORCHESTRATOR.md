# Phase 13 – Historical Download Orchestrator

## Scope

WO-014 implements the provider-independent orchestration layer for historical download jobs. The orchestrator coordinates the existing Historical Download Job Manager, the Provider SDK Foundation, and provider adapter skeletons.

This phase does **not** implement historical downloading, provider communication, parsing, persistence, scheduling, threads, processes, or trading logic.

## Responsibilities

The orchestrator is responsible for:

- receiving the next queued job through the Job Manager;
- moving only canonical queued jobs into running state through the approved Job Manager lifecycle;
- selecting a provider by static capability declarations and provider priority policy;
- validating asset-class and timeframe support from provider capabilities;
- resolving representative static symbols and timeframes through provider SDK interfaces;
- creating a logical provider reservation;
- emitting immutable orchestration events.

## Non-Responsibilities

The orchestrator must not:

- execute downloads;
- call `download_history`, `download_ticks`, or `fetch_metadata`;
- perform provider runtime probing;
- perform network or terminal communication;
- parse CSV or Parquet files;
- write files or database rows;
- create worker threads, processes, or distributed leases;
- retry jobs using timers or schedulers;
- generate features, signals, or trading decisions.

## Provider Selection

Provider selection is implemented by `StaticProviderSelector`.

Selection inputs:

- registered provider objects that inherit from `BaseProvider`;
- static `ProviderCapabilities` declarations;
- an explicit provider priority order;
- job metadata for `asset_class` and `canonical_symbol`;
- job timeframe.

Selection rules:

1. If the job provider is a concrete provider id, only that provider is considered.
2. If the job provider is `auto`, providers are evaluated in priority order.
3. A provider must declare `historical_candles` capability.
4. A provider must support the job asset class when asset class metadata is available.
5. A provider must support the requested timeframe.
6. Symbol and timeframe resolution must return a resolved or aggregation-compatible result.
7. Provider rejections are recorded as orchestration events before the successful assignment.

## Capability Validation

Capability validation is static only. It uses provider-declared metadata from the Provider SDK Foundation and provider skeletons.

No online provider verification is performed in WO-014.

## Reservation Model

`ProviderReservation` is a logical reservation record that associates a running job with the selected provider. It is an in-memory orchestration artifact only.

It does not provide:

- locks;
- distributed leases;
- worker ownership;
- scheduling guarantees;
- persistence.

## Events

WO-014 adds immutable orchestration events:

- `ProviderSelected`
- `ProviderRejected`
- `JobAssigned`
- `OrchestrationCompleted`

There is no event bus implementation.

## Failure Behavior

If no provider satisfies a running job after static validation, the orchestrator marks the job as failed through the Job Manager and emits `OrchestrationCompleted` with provider-selection failure metadata.

## Governance Classification

| Decision | Stability |
|---|---|
| Static provider selection based on capabilities and priority | Stable |
| Logical in-memory reservation | Provisional |
| No provider communication in orchestration | Stable |
| Rejection and assignment events without event bus | Stable |

## Validation Summary

WO-014 validation confirms:

- no HTTP imports;
- no provider runtime communication;
- no downloader execution;
- no parsing;
- no PostgreSQL interaction;
- no threading or multiprocessing;
- no trading logic;
- all existing tests plus orchestrator tests pass.
