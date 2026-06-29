# Phase 27 – Database Load Executor Skeleton

## Scope

WO-028 introduces the Database Load Executor Skeleton. It coordinates metadata-only preparation between:

- `LoadPlan`
- `DatabaseLoader`
- `DatabaseSessionBoundary`
- `PostgresConnectionAdapter`

It does not execute SQL, COPY, UPSERT, INSERT, UPDATE, DELETE, transactions, ORM persistence, filesystem IO, provider communication, threading, multiprocessing, or trading logic.

## Components

- `load_executor.py` – lifecycle coordinator.
- `load_execution_models.py` – immutable execution metadata/result models.
- `load_execution_events.py` – immutable execution lifecycle events.

## Lifecycle

1. Validate that a `LoadPlan` is explicitly approved for preparation.
2. Open a logical database session boundary.
3. Open the PostgreSQL connection adapter.
4. Run connection-level health status check.
5. Ask `DatabaseLoader` to validate and prepare the load plan.
6. Close adapter connection and logical session.
7. Return an immutable execution result and metadata-only events.

## Boundaries

The executor is an orchestration boundary only. It is intentionally not a load engine and has no authority to issue application SQL, mutate database tables, or persist market data.

## Remaining Work

Future phases must define actual execution strategy, transaction boundaries, COPY/UPSERT decisions, audit persistence, retry policy, and production-grade failure categorization.
