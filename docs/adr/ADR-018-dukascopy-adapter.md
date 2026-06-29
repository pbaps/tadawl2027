# ADR-018: Dukascopy Adapter Skeleton

## Status

Accepted for WO-010 gate review.

## Context

WO-009 introduced the shared Provider SDK Foundation, and WO-008 defined provider interface contracts. The project now needs a first concrete adapter skeleton to validate that the SDK can support a provider package without introducing downloader logic, provider API calls, parser logic, database loading, or trading behavior.

Dukascopy is the first provider skeleton because it is one of the approved target providers in the asset/data-source architecture and provider interface contract.

## Decision

Create a `trading_system.providers.dukascopy` package containing a concrete `DukascopyProvider` class that inherits from `BaseProvider` and resolves all abstract interface methods.

The adapter skeleton will:

- provide lifecycle methods with local state only;
- return static provider capability declarations;
- provide static representative symbol and timeframe mapping infrastructure;
- return a static provider-neutral health result;
- raise `NotImplementedError` for `download_history`, `download_ticks`, and `fetch_metadata`;
- avoid all provider network communication, authentication, parsing, caching, local storage, database loading, and trading logic.

## Consequences

- The project validates the provider SDK with a concrete provider package while keeping download implementation out of scope.
- Future Dukascopy implementation phases can extend the skeleton without changing core pipeline contracts.
- Provider-specific branching remains isolated in the provider package and does not affect pipeline, validation, sanitization, or database architecture.
- Static capability and mapping declarations must be verified in future provider implementation and audit phases.

## Stability

Provisional
