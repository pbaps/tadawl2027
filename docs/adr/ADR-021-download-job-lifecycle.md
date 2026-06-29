# ADR-021: Download Job Lifecycle

## Status

Accepted for WO-013 implementation review.

## Context

The historical data pipeline architecture requires reproducible, auditable, and
recoverable orchestration of historical download work. The orchestration layer
must remain provider-independent and must not contain provider communication,
parsing, persistence, or trading behavior.

A shared lifecycle is needed before future download execution phases so that
provider adapters and future workers can rely on a deterministic state model.

## Decision

Implement a provider-independent Historical Download Job Manager with:

- immutable job descriptors;
- explicit lifecycle states: pending, queued, running, completed, failed, and cancelled;
- strict legal transition validation;
- deterministic in-memory priority queue abstraction;
- immutable lifecycle event records;
- retry as a transition from failed back to queued with attempt accounting.

The job manager does not execute downloads, call providers, parse files, write to
databases, schedule work, or manage worker concurrency.

## Consequences

- Future downloader and worker implementations can attach to a stable lifecycle.
- Provider adapters remain isolated from orchestration state management.
- Job state transitions are testable without a provider, network, filesystem, or database.
- Persistence, scheduling, distributed execution, retry timing, and recovery storage remain future phases.

## Stability

Stable
