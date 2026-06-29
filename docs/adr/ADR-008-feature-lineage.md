# ADR-008: Feature Lineage

## Status

Accepted

## Context

Signals may depend on single-asset feature values or pair-level feature values. Debugging, reproducibility, and auditability require each signal to trace back to the precise feature inputs used.

## Decision

Signal feature references support exactly one of `feature_value_id` or `pair_feature_value_id` per row. Both fields are nullable individually, but a check constraint enforces that exactly one is present.

## Consequences

Signals can trace to single-asset and pair-level features while preventing ambiguous lineage rows. Future signal generation code must create one lineage row per referenced feature input.

## Stability

Stable
