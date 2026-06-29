# ADR-017: Provider SDK Foundation

## Status

Accepted for WO-009 gate review.

## Context

WO-008 defined provider interface and capability contracts. Before implementing any concrete provider, the project needs a shared SDK foundation that encodes the approved contracts in reusable abstract interfaces, immutable data types, capability declarations, health models, and normalized exceptions.

Without this foundation, each provider could independently interpret lifecycle, capability, error, symbol, and timeframe contracts, increasing the risk of provider-specific branching in the core pipeline.

## Decision

Implement a shared provider SDK foundation under `src/trading_system/providers/base/` containing:

- an abstract `BaseProvider` interface
- provider-independent capability types
- normalized provider exceptions
- provider health models
- immutable shared request/artifact/metadata types
- symbol resolution types
- timeframe resolution types

The foundation must not include concrete provider implementations, API calls, downloaders, parsers, database loaders, feature computation, signal generation, or trading logic.

## Consequences

- Future provider implementations can inherit from or conform to a common SDK foundation.
- Provider capability negotiation remains data-driven instead of provider-name-driven.
- Provider-specific failures can be normalized into a common exception hierarchy.
- Concrete provider phases can focus on adapter behavior without redefining shared contracts.
- The SDK becomes part of the stable implementation surface and must remain aligned with the approved contracts.

## Stability

Stable
