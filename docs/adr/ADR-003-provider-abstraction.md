# ADR-003: Provider Abstraction

## Status

Accepted

## Context

The project targets multiple data providers, including Dukascopy, MetaTrader 5, and Yahoo Finance, while allowing future providers. Provider capabilities and asset coverage vary by asset class, timeframe, broker, subscription, and availability.

## Decision

Providers are represented through configuration and metadata. Capabilities, symbols, priorities, and feasibility are separated from implementation code and provider integrations.

## Consequences

New providers can be added without redesigning the approved architecture. Provider verification and API integration remain future phases and are not included in the baseline.

## Stability

Stable
