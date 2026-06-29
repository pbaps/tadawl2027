# ADR-032: Archive Integrity Verification

## Status

Accepted

## Context

The project now has an archive manifest contract, write planning layer, and minimal raw archive writer. The next required capability is to verify that a written artifact matches the approved manifest and write result before any future database loading or downstream processing can trust it.

## Decision

Implement provider-independent archive integrity verification that reads an already-written artifact from a configured local storage root, calculates SHA-256, validates checksum, validates file size, validates logical artifact identity, and emits immutable integrity events.

The verifier does not load data into PostgreSQL, parse market data, manage retention, compress artifacts, communicate with providers, or participate in bulk ingestion.

## Consequences

- Archive integrity can be tested independently from providers and databases.
- Future loaders can require a successful integrity result before reading archived artifacts.
- SHA-256 becomes the active verification algorithm for this phase.
- Object storage, lifecycle, retention, and manifest persistence remain future work.

## Stability

Stable
