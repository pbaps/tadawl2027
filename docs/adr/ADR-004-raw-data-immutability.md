# ADR-004: Raw Data Immutability

## Status

Accepted

## Context

Historical market data may be corrected, cleaned, normalized, or aggregated after initial capture. Mutating raw provider records would reduce auditability and make later investigations difficult.

## Decision

Raw provider market data is treated as immutable. Corrections, normalization, and derived outputs belong in clean or derived layers, not by mutating raw records.

## Consequences

Auditability and reproducibility are preserved. Storage requirements may increase because raw and cleaned/derived records are retained separately.

## Stability

Stable
