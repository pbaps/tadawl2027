# ADR-028 – Dukascopy Minimal Historical Download

## Status

Accepted

## Context

The project has approved provider contracts, a provider SDK, provider skeletons, execution contracts, and an execution bridge. A minimal real provider execution capability is needed to prove that the architecture supports controlled provider communication without introducing bulk downloader behavior, parsing, storage, or database loading.

## Decision

Implement a minimal Dukascopy historical request path in the Dukascopy adapter using an injected client/transport abstraction.

The implementation supports only a controlled `EURUSD` / `1m` / one-day-or-smaller historical request path. It returns provider artifact metadata only and performs no parsing, archive writing, or database loading.

The client abstraction builds request metadata and delegates execution to injected transport. Tests use mocked transports only.

## Consequences

- The architecture can now exercise the provider execution boundary with a real adapter method.
- Provider communication remains isolated behind dependency injection.
- The implementation is intentionally not production-complete.
- Future phases must add production-grade request coverage, retries, parsing, archive writing, and persistence only through separate approved work orders.

## Stability

Provisional

## Non-Scope

- Bulk historical downloads
- Tick downloads
- CSV/binary parsing
- Archive writing
- Database loading
- Production retry/session management
- Trading logic
