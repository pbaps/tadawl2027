# Phase 26 - PostgreSQL Connection Adapter

## Scope

WO-027 implements a PostgreSQL-specific connection adapter behind the approved Database Session Boundary.

The adapter is limited to connection lifecycle:

- sanitized PostgreSQL connection configuration
- SQLAlchemy engine construction
- connection open
- connection close
- connection state reporting
- sanitized immutable metadata
- immutable connection events
- minimal connection-level health status

## Explicit Exclusions

WO-027 does not implement database loading, application statement execution, schema creation, migrations, persistence, connection pooling policy, retry policy, threading, multiprocessing, or trading logic.

## Security Boundary

Raw passwords are accepted only as optional input for SQLAlchemy engine construction. Password values must never appear in connection metadata, events, exceptions, logs, or validation records.

`password_source_indicator` is retained as sanitized metadata so operators can identify where credentials came from without exposing the credential value.

## Health Check

The health check is lifecycle-only. It reports healthy when the adapter currently owns an open connection and unavailable otherwise. It does not inspect schemas, query application tables, or validate market data.

## Testing Strategy

Tests use fakes/mocks by default. Any future real PostgreSQL test must be optional and skipped unless explicitly configured.
