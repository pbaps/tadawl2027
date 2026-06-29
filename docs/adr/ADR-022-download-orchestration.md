# ADR-022 – Historical Download Orchestration

## Status

Accepted for WO-014 implementation; pending gate review.

## Context

The project now has a provider-independent Historical Download Job Manager and provider skeletons that conform to the shared Provider SDK Foundation. A coordination layer is required to assign queued jobs to suitable providers without implementing download execution or provider communication.

The orchestration layer must preserve provider independence and must not introduce branches such as provider-specific runtime logic in the core pipeline.

## Decision

Implement a provider-independent Historical Download Orchestrator that:

- receives queued jobs from the Job Manager;
- uses static provider capability declarations and an explicit provider priority policy;
- validates asset-class and timeframe support;
- resolves static representative symbol and timeframe mappings;
- creates logical in-memory provider reservations;
- emits immutable orchestration events;
- never calls provider download, metadata-fetch, network, parsing, or storage methods.

Provider selection is delegated to a `StaticProviderSelector` that evaluates registered `BaseProvider` implementations by capability data rather than provider-specific branches.

## Consequences

Positive consequences:

- The pipeline can assign jobs without knowing provider implementation details.
- Provider capability negotiation remains data-driven.
- Future provider execution can be added behind already-defined boundaries.
- Job lifecycle and orchestration events remain auditable.

Tradeoffs:

- Real provider availability is not verified in this phase.
- Reservations are process-local and non-durable.
- Distributed scheduling and execution require a future approved phase.

## Stability

Stable for provider-independent orchestration boundaries and capability-based provider selection.

Provisional for the in-memory reservation model until distributed execution and persistence are approved.
