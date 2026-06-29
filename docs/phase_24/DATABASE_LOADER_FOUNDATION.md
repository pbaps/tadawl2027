# Phase 24 - Database Loader Foundation

## Scope

WO-025 introduces the provider-independent database loader foundation. The layer defines immutable contracts, load plans, loader preparation results, and lifecycle events for future loading of integrity-verified archive artifacts.

This phase does not execute database statements, connect to PostgreSQL, generate database write commands, manage transactions, use ORM persistence, perform filesystem IO, communicate with providers, start concurrent workers, or implement trading logic.

## Components

| Component | Responsibility |
|---|---|
| `load_contract.py` | Defines immutable load request, source, target, metadata, and contract version records. |
| `load_models.py` | Defines loader statuses, validation requirements, abstract strategy labels, UTC validation, and preparation results. |
| `load_plan.py` | Defines immutable load plans that bind a verified source artifact to a logical database target. |
| `load_events.py` | Defines immutable load lifecycle events. |
| `loader.py` | Defines the abstract preparation boundary that validates plans and returns immutable preparation outcomes. |

## Contract Summary

A future load request must include:

- a verified source artifact reference
- a logical destination target
- audit metadata
- a database load contract version

A load plan must include:

- source artifact identity
- destination schema/table identity
- abstract loading strategy
- expected record count when known
- validation requirements

The loader may prepare and validate plans, but it may not execute database operations.

## Validation Rules

WO-025 validates:

- immutable contracts, plans, events, and results
- UTC timestamps
- contract version prefix
- passed integrity status for sources
- logical relative artifact references
- identifier-like destination targets
- mandatory integrity validation requirements
- source/request and destination/request consistency

## Explicitly Excluded

- SQL execution
- COPY or UPSERT behavior
- INSERT, UPDATE, DELETE behavior
- transactions
- connection pools
- ORM persistence
- filesystem IO
- provider communication
- trading logic

## Future Work

Future phases must define explicit implementation work orders before adding actual database writes, production load strategies, PostgreSQL connections, COPY/UPSERT semantics, persistence audit records, or operational retry behavior.
