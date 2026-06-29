# ADR-036: Database Load Executor Skeleton

## Status
Accepted

## Context
The project has approved database load contracts, a loader preparation boundary, a database session boundary, and a PostgreSQL connection adapter. A coordination layer is needed before any future database loading implementation can be safely introduced.

## Decision
Implement a provider-independent Database Load Executor Skeleton that validates approved `LoadPlan` objects, opens/closes the session boundary, coordinates with the PostgreSQL connection adapter, invokes loader preparation, and emits immutable metadata-only execution events.

The executor must not execute SQL, perform COPY/UPSERT/INSERT/UPDATE/DELETE operations, manage transactions, persist ORM objects, touch files, communicate with providers, or implement trading logic.

## Consequences
The system gains an auditable lifecycle boundary for future database load execution without introducing data mutation risk. Future phases can attach real loading behavior behind this boundary with explicit governance approval.

## Stability
Stable
