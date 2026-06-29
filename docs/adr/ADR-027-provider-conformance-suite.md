# ADR-027: Provider Contract Conformance Suite

## Status

Accepted

## Context

The project now has a shared Provider SDK Foundation, provider skeletons, and a Provider Execution Bridge. Future concrete providers must conform to the official provider contracts without introducing provider-specific behavior into the core pipeline. A reusable conformance suite is needed before real provider implementation begins.

## Decision

Implement a provider-independent conformance validator and reusable validation rules. The suite checks interface completeness, capability declarations, metadata, health model, symbol resolution, and timeframe resolution without performing downloads, HTTP requests, filesystem IO, database access, parsing, or trading logic.

Provider conformance tests must use fake providers unless a future work order explicitly authorizes testing a concrete provider skeleton or adapter implementation.

## Consequences

- Future providers can be checked against the same contract expectations.
- Provider-specific branching remains outside shared validation rules.
- Real runtime communication remains excluded from conformance testing.
- Additional rules can be added as contracts mature.

## Stability

Stable
