# ADR-030 – Archive Write Planning Layer

## Status

Accepted

## Context

ADR-024 introduced metadata-only archive manifests. WO-021 introduced a structural Dukascopy parser contract. Before archive writing is implemented, the project needs a provider-independent planning layer that translates validated parser output and artifact manifests into deterministic write plans without performing any filesystem activity.

The architecture must preserve the separation between planning and execution so future archive writers can be audited, tested, and replaced independently.

## Decision

Implement an archive write planning layer that creates immutable metadata-only plans from:

- provider artifact metadata;
- parsed provider response models;
- archive manifests.

The planner validates metadata compatibility and produces logical archive locations, logical filenames, planned checksum algorithms, planned archive formats, and planning events.

The planner must not create files, create directories, calculate checksums, check filesystem state, parse records, contact providers, load databases, or run concurrent execution.

## Consequences

- Archive write intent becomes reviewable before any future IO implementation.
- Future archive writers can consume stable plan objects rather than parser-specific internals.
- Filesystem/storage concerns remain isolated from parser and manifest contracts.
- Production writing, checksum calculation, storage policy, and persistence remain future work.

## Stability

Stable

## Non-Scope

- archive writer implementation;
- filesystem or object-store IO;
- checksum calculation;
- compression;
- database persistence;
- parser changes;
- provider communication;
- trading logic.
