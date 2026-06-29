# ADR-013 – Provider-Independent Error Taxonomy

## Status

Accepted for WO-006 Project Manager review.

## Context

Dukascopy, MT5, Yahoo Finance, and future providers will expose different failure modes and terminology. Recovery, monitoring, and audit workflows need consistent classifications.

## Decision

Provider-specific errors will be normalized into a provider-independent taxonomy covering provider availability, rate limits, authentication, unsupported symbols/timeframes, unavailable date ranges, invalid requests, corrupt artifacts, validation failures, sanitization failures, storage failures, and unknown errors.

## Consequences

- Retry and recovery behavior can be designed independent of provider implementation.
- Audit and observability records can aggregate failures across providers.
- Provider adapters must map native errors into the shared taxonomy in a future implementation phase.
- Some provider-specific details may still need to be preserved as diagnostic metadata.

## Stability

Stable
