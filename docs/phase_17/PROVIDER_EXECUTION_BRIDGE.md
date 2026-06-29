# Phase 17 — Provider Execution Bridge

## Scope

WO-018 introduces the provider-neutral `ProviderExecutionBridge`. The bridge is the narrow boundary between `DownloadExecutionRequest` objects and `BaseProvider` implementations.

The bridge does **not** implement provider-specific behavior, HTTP, filesystem writes, archive writing, CSV/Parquet parsing, PostgreSQL loading, threading, multiprocessing, or trading logic.

## Responsibilities

The bridge:

- accepts a `DownloadExecutionRequest`;
- accepts a `BaseProvider`-compatible provider;
- verifies the provider identifier matches the request;
- converts the generic execution request into the provider SDK `HistoricalDownloadRequest` contract;
- invokes `BaseProvider.download_history()` abstractly;
- converts provider artifacts into `DownloadExecutionResult` artifact metadata;
- maps provider-neutral SDK exceptions into `DownloadExecutionError`;
- records immutable bridge events.

## Non-Responsibilities

The bridge does not:

- choose providers;
- manage job lifecycle;
- manage worker state;
- retry failed executions;
- write artifacts;
- persist results;
- parse provider data;
- implement concrete provider clients.

## Event Model

WO-018 adds immutable bridge events:

- `BridgeExecutionStarted`
- `BridgeExecutionCompleted`
- `BridgeExecutionFailed`
- `ProviderNotImplemented`

No event bus is implemented. Events are local immutable records for auditability and tests.

## NotImplemented Handling

Provider skeletons may still raise `NotImplementedError`. The bridge captures this as a failed `DownloadExecutionResult` with:

- `error_code = PROVIDER_NOT_IMPLEMENTED`
- `provider_error_category = permanent_failure`
- `retryable = false`

## Provider Error Mapping

The bridge maps the existing Provider SDK exception hierarchy into provider-neutral execution errors. Temporary and rate-limited provider errors are retryable. Unsupported assets, unsupported timeframes, authentication problems, data format failures, checksum mismatches, and explicit permanent failures are not retryable.

## Governance Status

This phase validates the execution boundary without implementing real downloads. Concrete provider execution remains future work.


## BP-005 Documentation Cleanup

AO-018 identified the following non-blocking items. BP-005 records them as carried-forward documentation/technical-debt items only; no implementation behavior is changed in this baseline.

- Unexpected provider or bridge exceptions currently map to failed execution results and should be reviewed for more precise future categorization.
- Future artifact mapping should carry an explicit artifact format rather than requiring consumers to infer format from URI-like values.
- `artifact.uri` is a logical artifact reference used for provider-neutral metadata. It is not a filesystem path and does not imply filesystem IO.
