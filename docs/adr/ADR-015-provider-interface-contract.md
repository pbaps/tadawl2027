# ADR-015: Provider Interface Contract

## Status

Accepted for WO-008 gate review.

## Context

The project must support Dukascopy, MetaTrader 5, Yahoo Finance, and future providers without changing the core historical data pipeline. Provider integration must follow Contract First Engineering so provider implementations can be added later without leaking provider-specific behavior into orchestration, validation, sanitization, staging, database loading, features, or signals.

## Decision

Define a provider interface contract that specifies mandatory adapter responsibilities, including initialize, shutdown, health_check, get_capabilities, resolve_symbol, resolve_timeframe, download_history, download_ticks, and fetch_metadata. The contract also standardizes provider metadata, health statuses, symbol/timeframe resolution outcomes, normalized error classes, and retry ownership boundaries.

The core pipeline will depend on contract outputs and capability declarations rather than provider-specific branching. Provider-specific details must remain inside provider adapters in future implementation phases.

## Consequences

- New providers can be integrated without redesigning the core pipeline.
- Provider behavior becomes auditable through standardized metadata, health, capability, and error outputs.
- Future implementation work must include adapter conformance tests.
- Some provider-specific optimizations may require adapter-local implementation rather than pipeline-level special cases.

## Stability

Stable
