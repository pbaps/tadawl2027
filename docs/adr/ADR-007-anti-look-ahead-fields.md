# ADR-007: Anti Look-Ahead Fields

## Status

Accepted

## Context

Feature and signal generation must avoid using information that would not have been available at decision time. This is especially important for backtesting, research reproducibility, and future production signal generation.

## Decision

Feature and signal records include approved availability metadata where appropriate: `available_at`, `as_of_time`, and `data_cutoff_time`.

- `available_at` records when the value became usable by the system.
- `as_of_time` records the market or analytical time represented by the value.
- `data_cutoff_time` records the latest input data timestamp allowed in the computation.

## Consequences

Future computations can prove what information was available at decision time. Implementations must populate these fields consistently when feature computation and signal generation are approved.

## Stability

Stable
