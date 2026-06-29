# ADR-009: Alembic Explicit Migrations

## Status

Accepted

## Context

The initial Phase 4 implementation required correction because using metadata-level create/drop calls inside Alembic was not sufficiently reviewable or production-appropriate.

## Decision

Initial and future production migrations must use explicit Alembic operations rather than `metadata.create_all` or `metadata.drop_all`.

## Consequences

Migrations are deterministic, reviewable, and production-appropriate. Future migration tests must continue to block metadata create/drop calls inside migration scripts.

## Stability

Stable
