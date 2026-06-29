# ADR-034: Database Session Boundary

## Status

Accepted

## Context

The Database Loader Foundation requires a clear lifecycle boundary before future
phases add any real database execution. The project needs a small, testable
abstraction that can describe opening and closing database sessions without
performing SQL, transactions, persistence, or data loading.

## Decision

Introduce a provider-independent Database Session Boundary with immutable
configuration, immutable session metadata, immutable lifecycle events, and a
strict state machine.

The boundary supports:

- configured
- open
- closed
- failed

The current implementation is metadata-only and does not expose a live database
connection object.

## Consequences

- Future loader execution can depend on session lifecycle semantics without
  coupling to a specific PostgreSQL client.
- Tests can verify lifecycle behavior without database infrastructure.
- Real connection management remains intentionally deferred.

## Stability

Stable
