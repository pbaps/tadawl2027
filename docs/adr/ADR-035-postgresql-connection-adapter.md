# ADR-035: PostgreSQL Connection Adapter

## Status

Accepted

## Context

The Database Loader Foundation and Database Session Boundary established provider-independent loading and session lifecycle contracts without opening a real database connection. The project now needs a PostgreSQL-specific connection lifecycle adapter while preserving the prohibition on data loading and business SQL.

## Decision

Implement a PostgreSQL connection adapter that creates a SQLAlchemy engine from sanitized configuration, opens and closes a connection, reports lifecycle state, exposes immutable sanitized metadata, and emits immutable connection events.

The adapter will not implement loading, schema work, migrations, transaction policy, pooling policy, retry policy, or application data statements.

## Consequences

- PostgreSQL connection lifecycle can be tested behind the approved session boundary.
- Secrets remain outside metadata and event payloads.
- Loader execution remains deferred to future Work Orders.
- Future PostgreSQL execution phases must build on this boundary instead of bypassing it.

## Stability

Stable
