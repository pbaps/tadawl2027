# ADR-029 – Dukascopy Response Parser Contract

## Status

Accepted

## Context

WO-020 introduced a minimal Dukascopy historical request path that returns provider artifact metadata only. A parser contract is now required to define how raw Dukascopy response payloads are structurally validated and normalized before any future staging, archive, or database work.

The project must keep parsing separate from provider communication, archive writing, database loading, feature generation, and trading logic.

## Decision

Implement a Dukascopy parser contract with immutable parser models and provider SDK-compatible parser errors.

The parser supports the controlled structured format `dukascopy_minimal_json_v1`. It accepts mappings or UTF-8 JSON bytes, validates top-level payload structure, validates required metadata and record fields, enforces UTC timestamps, and returns immutable parser models.

The parser does not calculate market data, persist data, archive data, export files, call providers, or access databases.

## Consequences

- Dukascopy parsing has a clear contract boundary before archive or database phases.
- Parser outputs are immutable and auditable.
- Provider-specific parser errors remain subordinate to the Provider SDK error hierarchy.
- Full production parsing, binary decoding, semantic validation, archive integration, and database loading remain future work.

## Stability

Provisional

## Non-Scope

- Complete Dukascopy binary parser
- CSV or Parquet export
- Tick parsing
- Archive writing
- Database loading
- Provider communication
- Trading logic
