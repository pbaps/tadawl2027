# ADR-019: MetaTrader 5 Adapter Skeleton

## Status

Accepted for WO-011 implementation scope.

## Context

The trading system requires multiple providers to conform to the provider interface contract and shared Provider SDK Foundation. After validating the shared SDK and Dukascopy skeleton, the architecture must demonstrate that MetaTrader 5 can be represented as a concrete provider skeleton without modifying shared SDK behavior or introducing terminal communication.

MT5 access is broker and terminal dependent. Symbol availability, exact symbol names, volume semantics, and history depth may vary by broker. Therefore WO-011 must avoid runtime detection and complete symbol population.

## Decision

Create a provider-specific `mt5` package containing a concrete `MT5Provider` skeleton that inherits from `BaseProvider`.

The adapter will:

- implement all required interface methods;
- use static capability declarations only;
- provide representative symbol mapping infrastructure only;
- provide representative timeframe mapping infrastructure only;
- integrate with the provider-neutral health model;
- raise `NotImplementedError` for methods requiring terminal communication.

The adapter will not import the `MetaTrader5` package and will not perform terminal initialization, login, shutdown, history download, tick download, metadata fetch, caching, parsing, or database loading.

## Consequences

The architecture can support MT5 as a concrete provider without changing the shared Provider SDK Foundation. Future phases can implement real terminal communication behind the same contract after approval.

Static capabilities and representative mappings must be treated as provisional until verified against supported brokers and account environments.

## Stability

Provisional
