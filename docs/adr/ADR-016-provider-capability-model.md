# ADR-016: Provider Capability Model

## Status

Accepted for WO-008 gate review.

## Context

Different market data providers expose different combinations of historical candles, tick data, live streaming, volume fields, corporate actions, trading calendars, symbol search, asset coverage, and timeframe coverage. Hardcoding provider-specific assumptions would make the pipeline brittle and difficult to extend.

## Decision

Use a provider-independent capability model. Capabilities are declared as data and may be scoped by provider, asset class, asset id, provider symbol, timeframe, region, exchange, or account profile. The pipeline must negotiate work using provider health, capability declarations, symbol resolution, timeframe resolution, historical depth, and known limitations.

The core pipeline must not use provider-specific branching such as `if provider == "..."`. Provider-specific logic belongs only inside the provider adapter implementation in a future phase.

## Consequences

- Capability negotiation becomes reproducible and auditable.
- New providers can be added by declaring capabilities and implementing the standard interface.
- Unsupported assets and timeframes become explicit outcomes rather than hidden failures.
- Future governance must keep capability declarations synchronized with verified provider behavior.

## Stability

Stable
