# ADR-031 – Raw Archive Writer

## Status

Accepted by implementation; pending gate review.

## Context

The approved archive planning layer can produce immutable archive write plans, but the system needs a minimal controlled way to prove that planned artifacts can be written through an abstraction without introducing a production archive subsystem.

## Decision

Implement a provider-independent `RawArchiveWriter` that executes an approved `ArchiveWritePlan` through an injected `Storage` interface. Provide a minimal `LocalFilesystemStorage` implementation for tests and local contract verification only.

The writer must:

- accept immutable archive write plans;
- accept byte payloads;
- create required logical directories through the storage abstraction;
- write the artifact through the storage abstraction;
- return immutable write results and immutable writer events;
- enforce conservative no-overwrite behavior by default.

The writer must not implement checksum calculation, compression, retention, lifecycle management, database loading, provider communication, bulk execution, concurrency, or trading logic.

## Consequences

The archive planning layer can now be executed safely in a minimal form. Storage remains abstract and replaceable. Production concerns such as checksum calculation, retention, object storage, idempotent archive lifecycle, and persistence remain explicit future work.

## Stability

Provisional
