# CO-013 Validation

## Related Work Order

WO-013 - Historical Download Job Manager

## Correction Date

2026-06-28

## Correction Scope

CO-013 corrects only the Historical Download Job Manager lifecycle bug where a queued job could be cancelled and later started from a stale queue snapshot.

## Exact Correction

`HistoricalDownloadJobManager.dequeue()` now:

1. pops queue snapshots until a valid current job is found;
2. reads the canonical current job from `_jobs`;
3. skips missing or stale queue entries;
4. starts only jobs whose current canonical state is exactly `QUEUED`;
5. emits `JobStarted` only for jobs actually transitioned from current `QUEUED` to `RUNNING`.

## Regression Coverage

Added tests for:

- enqueue -> cancel -> dequeue must not return the cancelled job as running;
- cancelled jobs remain terminal;
- `JobCancelled` is not followed by `JobStarted` for the same job;
- stale queue entries are skipped;
- existing valid queue behavior still works.

## Forbidden Scope Validation

Validated absence of:

- downloader execution;
- provider communication;
- HTTP clients;
- MT5/Yahoo/Dukascopy calls;
- CSV parsing;
- Parquet parsing;
- PostgreSQL interaction;
- threading;
- multiprocessing;
- trading logic.

## Test Result

```text
129 passed
```

## Conclusion

CO-013 resolves the blocking lifecycle bug and does not start any new phase.
