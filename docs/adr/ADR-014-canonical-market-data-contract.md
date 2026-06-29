# ADR-014: Canonical Market Data Contract

## Status

Accepted for WO-007 Project Manager review.

## Context

Future provider adapters, validators, sanitizers, staging layers, and database loaders require a single provider-independent record contract. Without a formal contract, each implementation could interpret timestamps, volume fields, quality status, and audit metadata differently, increasing the risk of look-ahead bias, non-reproducible pipelines, and inconsistent database loads.

## Decision

The project adopts `docs/contracts/MARKET_DATA_CONTRACT.md` as the official canonical market data contract for candles and ticks.

The contract defines:

- canonical candle fields;
- canonical tick fields;
- UTC and provider timestamp handling;
- candle open-time convention;
- volume semantics;
- allowed quality statuses;
- nullability expectations;
- metadata required for reproducibility;
- contract versioning rules;
- validation expectations.

All future provider adapters and pipeline stages must emit or consume records according to the contract version they declare. Provider-specific unsupported fields must remain null rather than fabricated.

## Consequences

- Provider integrations become easier to compare and audit.
- Validators and sanitizers can be contract-driven.
- Database loaders can reject unsupported or ambiguous contract versions.
- Future implementations must explicitly handle optional fields and provider-specific limitations.
- Weekly and monthly boundary rules remain dependent on a future session/calendar policy.

## Stability

Stable
