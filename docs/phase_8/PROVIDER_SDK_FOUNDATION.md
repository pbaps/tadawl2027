# Provider SDK Foundation

## Document Control

- Project: `trading_system`
- Work Order: WO-009
- Phase: Phase 8 - Provider SDK Foundation
- Governance: Governance v2.0
- Status: Completed for Project Manager review
- Scope: Shared provider SDK foundation only

## Purpose

WO-009 implements the shared Provider SDK Foundation required by the approved contract-first architecture. It provides reusable abstractions that concrete providers must inherit from or conform to in future phases.

This phase intentionally does not implement any concrete provider, downloader, parser, API client, database loader, feature computation, signal generation, or trading logic.

## Source Contract Alignment

The SDK foundation conforms to:

- `docs/contracts/MARKET_DATA_CONTRACT.md`
- `docs/contracts/PROVIDER_INTERFACE_CONTRACT.md`
- `docs/adr/ADR-015-provider-interface-contract.md`
- `docs/adr/ADR-016-provider-capability-model.md`

## Implemented Modules

| Module | Responsibility |
|---|---|
| `providers/base/provider.py` | Abstract provider lifecycle and market-data operations. |
| `providers/base/capabilities.py` | Generic provider capability model and capability negotiation helpers. |
| `providers/base/exceptions.py` | Standard normalized provider exception hierarchy. |
| `providers/base/health.py` | Provider health status and health check result models. |
| `providers/base/types.py` | Shared immutable request, artifact, metadata, and runtime context types. |
| `providers/base/symbol_mapper.py` | Canonical-to-provider symbol resolution request/result types. |
| `providers/base/timeframe_mapper.py` | Canonical-to-provider timeframe resolution request/result types. |
| `providers/base/__init__.py` | Public SDK exports. |

## Abstract Provider Interface

`BaseProvider` defines the mandatory provider interface:

- `initialize`
- `shutdown`
- `health_check`
- `get_capabilities`
- `resolve_symbol`
- `resolve_timeframe`
- `download_history`
- `download_ticks`
- `fetch_metadata`

All methods are abstract. Future concrete providers must implement them outside this phase.

## Capability Model

Capabilities are generic data declarations. The SDK defines provider-independent capability values for:

- historical candles
- tick data
- live streaming
- minute, daily, weekly, and monthly history
- bid and ask prices
- spread
- tick volume and real volume
- corporate actions
- trading calendar
- symbol search

The model supports capability checks without provider-specific branches.

## Exception Hierarchy

The SDK implements normalized exceptions for:

- `AuthenticationError`
- `ConnectionError`
- `ProviderUnavailableError`
- `RateLimitError`
- `UnsupportedAssetError`
- `UnsupportedTimeframeError`
- `TemporaryFailure`
- `PermanentFailure`
- `DataFormatError`
- `ChecksumMismatch`

Each exception inherits from `ProviderError` and has a retry classification.

## Health Model

Provider health supports:

- `healthy`
- `degraded`
- `unavailable`

Health checks are informational and do not download market data.

## Symbol and Timeframe Resolution

The SDK provides immutable request/result types for:

- canonical symbol resolution
- canonical timeframe resolution
- unsupported, ambiguous, unmapped, aggregation-required, and paid-provider-required outcomes

No provider mappings are included.

## Shared Types

The SDK provides immutable structures for:

- runtime context
- UTC datetime ranges
- historical download requests
- tick download requests
- provider artifact references
- provider metadata

These types store contracts and references only. They do not parse files, download data, or write to a database.

## Validation Scope

WO-009 validates that:

- the provider interface is abstract and complete
- capability names match the contract
- exception hierarchy and retry classes are normalized
- health status values are supported
- symbol/timeframe resolution types enforce required contract rules
- shared data types are immutable and UTC-safe
- no concrete provider package exists
- no forbidden runtime integration imports are present

## Explicit Non-Scope

WO-009 does not include:

- Dukascopy implementation
- MetaTrader 5 implementation
- Yahoo Finance implementation
- downloader implementation
- API calls
- CSV or Parquet parsing
- database loading
- feature computation
- signal generation
- trading logic
