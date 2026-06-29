# ADR-001: UTC Everywhere

## Status

Accepted

## Context

The project will handle historical candles, live market data, ingestion metadata, feature values, trading signals, quality reports, and audit records across providers, exchanges, and asset classes. Local exchange times and provider-specific timestamps may differ, which creates risk for ordering, reproducibility, and anti look-ahead validation.

## Decision

All persisted timestamps use timezone-aware UTC semantics. Architecture and schema fields that represent event time, availability time, cutoff time, creation time, or update time must be interpreted as UTC.

## Consequences

Temporal comparisons, ingestion windows, feature availability, and signal generation remain consistent across providers and exchanges. Future ingestion and presentation layers may convert from/to local time, but persisted records must remain UTC.

## Stability

Stable
