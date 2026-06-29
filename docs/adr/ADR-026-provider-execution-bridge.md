# ADR-026: Provider Execution Bridge

## Status

Accepted

## Context

The download foundation now includes job lifecycle management, orchestration, execution request/result contracts, artifact manifests, and a worker skeleton. A provider-neutral boundary is needed so workers can eventually ask provider adapters to execute a historical data request without embedding provider-specific logic in the worker, orchestrator, or shared SDK.

## Decision

Introduce a `ProviderExecutionBridge` that accepts a `DownloadExecutionRequest` and a `BaseProvider` instance, invokes the provider contract abstractly, and returns a provider-neutral `DownloadExecutionResult`.

The bridge will:

- call only Provider SDK contract methods;
- avoid provider-specific branching;
- convert successful provider artifacts into execution result metadata;
- convert `NotImplementedError` into a failed provider-not-implemented result;
- map Provider SDK exceptions into `DownloadExecutionError`;
- emit immutable bridge event records.

The bridge will not implement real downloads, HTTP, filesystem writes, parsing, persistence, retries, worker pools, or trading logic.

## Consequences

- Worker and provider execution concerns remain separated.
- Existing provider skeletons can remain incomplete while the bridge still handles them deterministically.
- Future concrete providers can be added without changing job, worker, orchestration, or database architecture.
- Future phases must still implement real provider adapters and artifact production.

## Stability

Stable


## BP-005 Carried-Forward Notes

BP-005 records AO-018 non-blocking items as technical debt: unexpected exception mapping review, explicit artifact format representation, and clarification that `artifact.uri` is a logical artifact reference rather than a filesystem path. No implementation change is part of BP-005.
