# Provider Interface Contract

## Document Control

- Project: `trading_system`
- Work Order: WO-008
- Phase: Phase 7 - Provider Interface Contracts
- Governance: Governance v2.0
- Status: Approved for gate review
- Contract version: `provider-interface-contract/v1`
- Scope: Architecture and interface specification only

This document defines the official provider interface contracts that every current and future market data provider must satisfy before it can participate in the historical data pipeline. It intentionally defines contracts only. It does not implement provider adapters, API clients, downloaders, parsers, database loaders, or trading logic.

## 1. Provider Adapter Contract

Every provider adapter must expose the same conceptual interface so the core pipeline can interact with providers without provider-specific branching.

| Operation | Responsibility | Input Contract | Output Contract | Failure Contract |
|---|---|---|---|---|
| `initialize` | Prepare provider resources and validate configuration shape. | Provider configuration, credentials reference if required, runtime context. | Initialization result with provider id, version, and readiness state. | AuthenticationError, ConnectionError, ProviderUnavailableError, PermanentFailure. |
| `shutdown` | Release provider-owned resources. | Runtime context. | Shutdown result. | TemporaryFailure for recoverable cleanup issues. |
| `health_check` | Report current provider availability without downloading market data. | Optional requested capability scope. | Health status: `healthy`, `degraded`, or `unavailable`, with reason codes. | ProviderUnavailableError only when health cannot be determined. |
| `get_capabilities` | Return provider-independent capability declarations. | Provider id and optional asset/timeframe scope. | Provider capability document. | PermanentFailure if capability metadata is malformed. |
| `resolve_symbol` | Map canonical asset identifiers to provider symbols. | `asset_id`, canonical symbol, asset class. | Symbol resolution result with provider symbol or unsupported status. | UnsupportedAssetError, PermanentFailure for ambiguous mapping. |
| `resolve_timeframe` | Map canonical timeframe to provider-native timeframe. | Canonical timeframe, asset id, provider symbol. | Timeframe resolution result with native timeframe or unsupported status. | UnsupportedTimeframeError. |
| `download_history` | Produce a provider response reference for historical candles. | Download request contract: asset, provider symbol, timeframe, time range, contract version. | Download response manifest reference; no parsed canonical records required at this contract layer. | RateLimitError, TemporaryFailure, PermanentFailure, DataFormatError, ChecksumMismatch. |
| `download_ticks` | Produce a provider response reference for historical ticks where supported. | Tick download request contract: asset, provider symbol, time range, contract version. | Download response manifest reference. | UnsupportedAssetError, RateLimitError, TemporaryFailure, PermanentFailure, DataFormatError, ChecksumMismatch. |
| `fetch_metadata` | Return provider metadata needed for auditability and reproducibility. | Provider id, optional asset/timeframe scope. | Provider metadata document. | TemporaryFailure or PermanentFailure. |

### Adapter responsibility boundaries

Provider adapters own provider-specific communication semantics and provider-native metadata interpretation. They must not own pipeline retries, sanitization policy, validation policy, canonical database insertion, feature computation, signal generation, or trading decisions.

### Core pipeline responsibility boundaries

The core pipeline owns job orchestration, idempotency checks, retry policy execution, validation routing, sanitization routing, archive/staging naming conventions, audit records, and database loader coordination in future implementation phases.

## 2. Provider Capability Contract

Capabilities are declared data, not code branches. The pipeline must ask what a provider supports and route work based on the declared capability model.

### Capability fields

| Capability | Type | Meaning |
|---|---|---|
| `historical_candles` | boolean | Provider can supply historical candle data. |
| `tick_data` | boolean | Provider can supply tick-level data. |
| `live_streaming` | boolean | Provider can supply live updates. |
| `minute_history` | boolean | Provider supports minute-level history. |
| `daily_history` | boolean | Provider supports daily history. |
| `weekly_history` | boolean | Provider supports weekly history. |
| `monthly_history` | boolean | Provider supports monthly history. |
| `bid_prices` | boolean | Provider can return bid prices. |
| `ask_prices` | boolean | Provider can return ask prices. |
| `spread` | boolean | Provider can return or derive spread. |
| `tick_volume` | boolean | Provider can return tick volume. |
| `real_volume` | boolean | Provider can return real/exchange volume where applicable. |
| `corporate_actions` | boolean | Provider can return split/dividend/action metadata. |
| `trading_calendar` | boolean | Provider can return or reference trading calendar metadata. |
| `symbol_search` | boolean | Provider supports symbol discovery/search. |

### Capability dimensions

A capability declaration must be scoped by provider and may be further scoped by asset class, asset id, provider symbol, timeframe, region, exchange, or account profile. This avoids hardcoding assumptions such as all assets from a provider having identical support.

### Capability negotiation

The pipeline must negotiate in this order:

1. Confirm provider is healthy enough for the requested operation.
2. Confirm the provider declares the required high-level capability.
3. Resolve the canonical asset into a provider symbol.
4. Resolve the canonical timeframe into a provider timeframe.
5. Confirm historical depth and unsupported-field limitations.
6. Construct a job plan or mark the request unsupported.

The pipeline must not use logic equivalent to `if provider == "dukascopy"`. Provider-specific behavior belongs inside provider adapters and provider capability declarations.

## 3. Symbol Resolution Contract

Symbol resolution converts canonical project assets into provider-native symbols.

### Required behavior

- Input must include `asset_id`, `canonical_symbol`, `asset_class`, and provider id.
- Output must include `resolution_status`, `provider_symbol`, `confidence`, and optional `reason`.
- `resolution_status` values: `resolved`, `unsupported`, `ambiguous`, `unmapped`.
- Unsupported or unmapped symbols must be explicit, auditable outcomes, not silent null behavior.
- Ambiguous mappings must fail closed until governance or configuration resolves the ambiguity.

### Mapping ownership

The canonical asset universe owns canonical asset identity. Provider configuration owns provider-native symbol mapping. Provider adapters may validate or enrich resolution, but must not redefine canonical asset identity.

## 4. Timeframe Resolution Contract

Timeframe resolution converts canonical project timeframes into provider-native representations.

### Required behavior

- Input must include canonical timeframe and provider id.
- Output must include `resolution_status`, native timeframe, and optional aggregation requirements.
- `resolution_status` values: `resolved`, `unsupported`, `requires_aggregation`, `requires_paid_provider`.
- Unsupported timeframe behavior must be explicit and must not fall back silently.

### Canonical timeframe alignment

The canonical historical timeframe remains `1m`. Derived timeframes remain governed by approved market data and pipeline architecture. Provider-native daily, weekly, or monthly data may be used only when the source priority and contract rules allow it.

## 5. Provider Metadata Contract

Every provider must expose metadata required for auditability and reproducibility.

| Field | Requirement |
|---|---|
| `provider_id` | Required stable provider identifier. |
| `provider_name` | Required human-readable name. |
| `provider_version` | Required adapter/provider contract implementation version once implemented. |
| `contract_version` | Required provider interface contract version. |
| `timezone` | Required provider-native timestamp timezone or UTC if provider-native UTC. |
| `supported_assets` | Required capability-scoped asset or asset-class declaration. |
| `supported_timeframes` | Required list or scoped declaration. |
| `history_depth` | Required architectural declaration; may vary by asset/timeframe. |
| `known_limitations` | Required list, empty if none known. |
| `authentication_required` | Required boolean or scoped declaration. |
| `rate_limit_profile` | Required architectural declaration when known. |
| `data_license_notes` | Required if license limits downstream retention or use. |

## 6. Error Contract

Provider adapters must normalize provider-specific failures into standard provider errors.

| Error | Meaning | Retry Class |
|---|---|---|
| `AuthenticationError` | Credentials missing, expired, rejected, or unauthorized. | Usually permanent until configuration changes. |
| `ConnectionError` | Network or connection transport failure. | Temporary unless repeated beyond policy. |
| `ProviderUnavailableError` | Provider service is unavailable or in outage. | Temporary/degraded. |
| `RateLimitError` | Provider rate limit or quota exceeded. | Temporary with backoff. |
| `UnsupportedAssetError` | Asset not supported by provider. | Permanent for the current request. |
| `UnsupportedTimeframeError` | Timeframe not supported by provider. | Permanent unless alternate aggregation is allowed. |
| `TemporaryFailure` | Recoverable provider failure. | Retryable by pipeline/job manager policy. |
| `PermanentFailure` | Non-recoverable failure for the request. | Not retryable. |
| `DataFormatError` | Provider response format incompatible with declared contract. | Usually permanent until adapter/provider fixed. |
| `ChecksumMismatch` | Downloaded artifact checksum does not match manifest or expected checksum. | Retryable first; escalates if repeated. |

## 7. Retry Ownership

Retry execution is owned by the pipeline job manager, not by provider adapters.

### Rationale

Centralized retry ownership preserves auditability, deterministic job lifecycle transitions, idempotency, and consistent backoff rules across providers. Provider adapters may expose retry hints such as `retry_after`, rate-limit reset time, or provider-specific diagnostic codes, but they must not independently loop or hide failed attempts.

### Layer responsibilities

| Layer | Retry Responsibility |
|---|---|
| Provider adapter | No retry loops; normalize errors and expose retry hints. |
| Downloader orchestration layer | Executes a single requested provider operation and returns the result/error. |
| Pipeline job manager | Owns retry count, backoff schedule, state transitions, and terminal failure classification. |
| Audit/observability layer | Records each attempt and retry decision. |

## 8. Health Contract

Provider health checks must produce provider-independent status.

| Health Status | Meaning | Pipeline Behavior |
|---|---|---|
| `healthy` | Provider is available for requested capability. | Jobs may be scheduled normally. |
| `degraded` | Provider partially available, rate-limited, slow, or missing a non-critical capability. | Jobs may be deferred, throttled, or routed to lower priority provider. |
| `unavailable` | Provider cannot serve requested operation. | Jobs must not be started for that provider. |

Health checks must not download market data as a side effect. They may check configuration validity, metadata availability, provider status endpoints in future implementation, or cached operational status.

## 9. Capability Negotiation Without Provider Branching

The core pipeline must operate on capability declarations and resolution outcomes.

Provider-specific code is only permitted inside the corresponding provider adapter implementation in a future phase. The rest of the system must depend on:

- provider id
- capability document
- symbol resolution result
- timeframe resolution result
- provider metadata
- normalized error contract
- canonical market data contract

This preserves provider independence and allows Dukascopy, MetaTrader 5, Yahoo Finance, and future providers to coexist behind the same contract.

## 10. Future Extensibility

A future provider can be added by supplying:

1. Provider metadata declaration.
2. Capability declaration.
3. Symbol/timeframe resolution mappings.
4. Adapter implementation conforming to this contract.
5. Tests demonstrating contract compliance.

Adding a provider must not require structural changes to the pipeline, validation, sanitization, database schema, canonical market data contract, or governance framework.

## Validation Expectations

WO-008 validates this specification by ensuring documentation and governance files are updated while source code, database models, Alembic migrations, configs, and tests remain unchanged.
