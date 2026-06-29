# ADR-002: Canonical Historical Timeframe = 1m

## Status

Accepted

## Context

The project requires a consistent base layer for historical market data across forex, crypto, metals, equities, ETFs, energy assets, bonds, and currency indexes. Higher timeframes must be reproducible and traceable to an approved lower-level input.

## Decision

The canonical historical timeframe is `1m`. Approved derived timeframes are generated from canonical or approved lower-granularity records according to future aggregation/session rules.

## Consequences

Feature computation and aggregation rules have a stable base layer. Weekly and monthly aggregation still require a formal session/calendar policy before production aggregation workflows.

## Stability

Stable
