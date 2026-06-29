# ADR-010 – Historical Pipeline Provider Adapters

## Status

Accepted for WO-006 Project Manager review.

## Context

The historical data pipeline must support Dukascopy, MetaTrader 5, Yahoo Finance, and future providers without coupling orchestration logic to provider-specific behavior.

## Decision

Historical data access will be designed around provider adapter contracts. Adapters are responsible for provider identity, symbol translation, capability declaration, request planning, raw response classification, and provider-specific error normalization. Pipeline orchestration will depend on the adapter contract and approved provider configuration rather than direct provider APIs.

## Consequences

- New providers can be introduced without redesigning the pipeline workflow.
- Provider quirks remain isolated behind adapter boundaries.
- Future implementation must still create concrete adapters under an approved implementation work order.
- Adapter contract tests will be required in future implementation phases.

## Stability

Stable
