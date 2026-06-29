# ADR-012 – Idempotent Historical Download Jobs

## Status

Accepted for WO-006 Project Manager review.

## Context

Historical data workflows must be recoverable and safe to rerun. Provider failures, partial data, retries, and future distributed execution can otherwise create duplicate artifacts or inconsistent staging outputs.

## Decision

Historical download jobs will use deterministic request identities and idempotency keys derived from provider, asset, symbol, timeframe, requested range, provider capability profile version, and pipeline transformation version. Durable job states, manifests, checksums, and artifact paths will allow safe retry and recovery from the last completed stage.

## Consequences

- Re-running the same job can reuse existing artifacts when inputs are unchanged.
- Forced refreshes must create a new artifact version instead of overwriting prior evidence.
- Future implementation must carefully define request hashing and artifact versioning.
- Distributed execution can be added later without changing the conceptual job model.

## Stability

Stable
