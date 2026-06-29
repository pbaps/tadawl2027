# ADR-020: Yahoo Finance Adapter Skeleton

## Status

Accepted for WO-012 implementation scope.

## Context

The trading system requires provider adapters to conform to the canonical market data contract, provider interface contract, provider capability model, and shared Provider SDK Foundation. After validating the shared SDK with Dukascopy and MetaTrader 5 skeletons, the architecture must also demonstrate support for Yahoo Finance without changing shared SDK behavior.

Yahoo Finance availability, intraday depth, adjusted data semantics, corporate-action behavior, symbol formats, and volume availability vary by asset and provider policy. Therefore WO-012 must avoid online verification, third-party client imports, runtime detection, and complete production mapping tables.

## Decision

Create a provider-specific `yahoo` package containing a concrete `YahooFinanceProvider` skeleton that inherits from `BaseProvider`.

The adapter will:

- implement all required provider interface methods;
- use static provisional capability declarations only;
- provide representative symbol mapping infrastructure only;
- provide representative timeframe mapping infrastructure only;
- integrate with the provider-neutral health model;
- raise `NotImplementedError` for methods requiring external communication.

The adapter will not import Yahoo-specific third-party client packages, perform HTTP requests, download history, download ticks, fetch metadata, cache data, parse files, load databases, or implement trading logic.

## Consequences

The architecture can support Yahoo Finance as a concrete provider skeleton without changing the shared Provider SDK Foundation or core pipeline contracts.

Future phases can implement real Yahoo Finance integration behind the same provider interface after explicit approval. Static capabilities and representative mappings must remain provisional until verified against accepted data-source policies and supported assets.

## Stability

Provisional
