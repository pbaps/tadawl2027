# Phase 18 – Provider Contract Conformance Test Suite

## Status

Implemented by WO-019.

## Objective

The Provider Contract Conformance Test Suite provides reusable, provider-independent checks for any `BaseProvider` implementation. It validates provider contract shape and metadata without executing provider runtime communication, downloads, parsing, storage, or trading logic.

## Scope

The suite validates:

- inheritance from `BaseProvider`
- required provider interface methods
- provider capability declarations
- provider metadata shape and consistency
- health model compliance
- symbol resolution contract behavior
- timeframe resolution contract behavior

## Non-Scope

The suite does not:

- download data
- call provider APIs
- perform HTTP requests
- read or write files
- parse CSV or Parquet
- load PostgreSQL
- use provider-specific branching
- execute trading logic

## Components

### `ProviderConformanceValidator`

A reusable validator that accepts a provider instance and representative symbol/timeframe resolution requests. It returns an immutable `ConformanceResult` with zero or more `ConformanceViolation` records.

### Conformance Rules

Rules are implemented as independent validation functions so future providers can reuse or compose them:

- `validate_interface_completeness`
- `validate_capabilities_model`
- `validate_provider_metadata`
- `validate_health_model`
- `validate_symbol_resolution`
- `validate_timeframe_resolution`

## Provider Runtime Isolation

The conformance suite intentionally avoids calling:

- `download_history`
- `download_ticks`
- provider-specific runtimes
- concrete external services

Tests use fake providers only.

## Reusability

Future providers can be validated by constructing a `ProviderConformanceValidator` with provider-neutral representative requests and passing any `BaseProvider` implementation to `validate()`.

## Governance

This phase follows Governance v2.0 and is linked to ADR-027.
