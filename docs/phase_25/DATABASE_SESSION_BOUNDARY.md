# Phase 25 – Database Session Boundary

## Scope

WO-026 introduces a provider-independent database session boundary. The boundary
models session configuration, lifecycle metadata, and lifecycle events only.

It does **not** execute SQL, generate SQL, run migrations, manage transactions,
use ORM persistence, load data, touch files, communicate with providers, or
implement trading logic.

## Components

- `DatabaseSessionConfiguration`: immutable configuration metadata required to
  open a logical session.
- `DatabaseSessionMetadata`: immutable session metadata including identifier,
  UTC creation timestamp, backend identifier, state, and close timestamp when
  applicable.
- `DatabaseSessionBoundary`: lifecycle coordinator with `open_session()`,
  `close_session()`, and `report_state()`.
- `DatabaseSessionEvent`: immutable metadata event for open, close, and open
  failure.

## Lifecycle

Allowed lifecycle:

```text
configured -> open -> closed
configured -> failed
```

Closed and failed states are terminal. Reopening a terminal session is rejected.

## Design Constraints

- UTC timestamps are mandatory.
- Configuration metadata is immutable after construction.
- Session metadata contains no live connection handle.
- Session events are metadata-only records.
- No connection pooling or database statement execution is introduced.

## Future Work

Future phases may add concrete PostgreSQL connection management, transaction
boundaries, loader execution, COPY/UPSERT strategies, and operational safeguards
under separate Work Orders.
