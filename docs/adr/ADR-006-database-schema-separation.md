# ADR-006: Database Schema Separation

## Status

Accepted

## Context

The project must support metadata, raw market data, clean data, live data, ingestion jobs, quality reports, feature storage, signals, audit logs, and system configuration without creating unclear ownership boundaries.

## Decision

The PostgreSQL design uses separate logical schemas: `ref`, `market_raw`, `market_clean`, `market_live`, `ingestion`, `quality`, `features`, `signals`, `audit`, and `config`.

## Consequences

Domain boundaries are explicit and future scaling can be managed per logical area. Cross-schema foreign keys must follow approved dependency boundaries and avoid circular dependencies.

## Stability

Stable
