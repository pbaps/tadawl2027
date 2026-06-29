# ADR-033 - Database Loader Foundation

## Status

Accepted by implementation; pending gate review for WO-025.

## Context

The project now has an archive integrity verification layer that can confirm archived artifacts match approved manifests. The next architectural boundary needs to define how verified artifacts will later be prepared for database loading without introducing database writes prematurely.

## Decision

Introduce a provider-independent Database Loader Foundation made of immutable contracts, load plans, validation requirements, lifecycle events, and an abstract loader preparation boundary.

The foundation validates metadata and produces immutable preparation results only. It does not execute database statements, connect to PostgreSQL, manage transactions, persist ORM objects, perform filesystem IO, communicate with providers, or implement trading logic.

## Consequences

- Future database loading work can build on stable contracts.
- Archive integrity results can be linked to logical database targets without executing writes.
- The project keeps database execution isolated behind future, explicit work orders.
- COPY, UPSERT, transactions, and production persistence remain deferred.

## Stability

Stable
