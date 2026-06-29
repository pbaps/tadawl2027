# Canonical Market Data Contract

## Document Control

- Project: `trading_system`
- Phase: Phase 6 / WO-007
- Contract name: Canonical Market Data Contract
- Contract version: `market-data-contract-v1.0`
- Governance version: Governance v2.0
- Status: Approved-for-review specification
- Scope: Architecture and contract specification only

This document defines the canonical market data records that all future provider adapters, validators, sanitizers, staging layers, and database loaders must use. It is contract-first: implementation must conform to this document rather than redefining fields in provider-specific code.

## 1. Candle Contract

### Purpose

The canonical candle record represents one OHLCV interval for one asset, one provider, and one timeframe. It is the normalized shape used after provider-specific acquisition and before validation, sanitization, staging, or database loading.

### Canonical Fields

| Field | Type expectation | Required | Nullable | Allowed values / notes |
|---|---|---:|---:|---|
| `asset_id` | string | yes | no | Internal approved asset identifier from the asset universe. |
| `canonical_symbol` | string | yes | no | Provider-independent symbol used by the project. |
| `provider` | string / provider enum value | yes | no | Approved provider identifier such as `dukascopy`, `mt5`, `yahoo`, or a future configured provider. |
| `provider_symbol` | string | yes | no | Symbol used by the provider for the asset. |
| `timeframe` | string | yes | no | Approved timeframe such as `1m`, `5m`, `15m`, `1h`, `4h`, `1d`, `1w`, `1mo`. |
| `timestamp_utc` | UTC timestamp | yes | no | Canonical candle timestamp in UTC using the project candle-time convention. |
| `provider_timestamp` | timestamp or string timestamp | yes | yes | Original provider timestamp preserved for audit and normalization review. |
| `open` | decimal | yes | no | Decimal price. Precision must preserve provider fidelity until storage-layer rules apply. |
| `high` | decimal | yes | no | Must be greater than or equal to open, low, and close unless rejected. |
| `low` | decimal | yes | no | Must be less than or equal to open, high, and close unless rejected. |
| `close` | decimal | yes | no | Decimal price. |
| `volume` | decimal | no | yes | Provider-reported generic volume when available. |
| `tick_volume` | decimal/integer | no | yes | Count-like tick volume when provided by the source. |
| `real_volume` | decimal | no | yes | Exchange or broker real volume when available. |
| `spread` | decimal | no | yes | Provider spread when available or computed in a documented stage. |
| `is_complete` | boolean | yes | no | `true` only when the candle interval is complete under the time contract. |
| `quality_status` | string / enum value | yes | no | Must use the Quality Contract values. |
| `source_file` | string/path reference | yes | yes | Immutable raw/staging file reference where applicable. May be null before file materialization. |
| `ingestion_job_id` | UUID/string reference | yes | yes | Job reference where a job context exists. May be null for manual dry-run contract samples. |
| `available_at` | UTC timestamp | yes | no | Earliest time the record is available to downstream consumers. |
| `as_of_time` | UTC timestamp | yes | no | Market-data knowledge time used for reproducibility and anti look-ahead controls. |
| `data_cutoff_time` | UTC timestamp | yes | no | Latest source data timestamp allowed to influence this record. |

### Precision Expectations

- Prices and volumes are decimal values, not floating-point conceptual values.
- Future implementation may select database precision per schema rules, but provider adapters must not truncate precision before canonical validation.
- Scientific notation should be normalized to decimal representation before persisted staging.

### Timezone Rules

- `timestamp_utc`, `available_at`, `as_of_time`, and `data_cutoff_time` must be UTC.
- `provider_timestamp` preserves source semantics and may be converted into UTC only in an explicitly documented normalization step.

## 2. Tick Contract

### Purpose

The canonical tick record represents one point-in-time market observation from a provider. It supports bid/ask feeds, last-trade feeds, and provider-specific partial tick fields while preserving audit metadata.

### Canonical Fields

| Field | Type expectation | Required | Nullable | Allowed values / notes |
|---|---|---:|---:|---|
| `asset_id` | string | yes | no | Internal approved asset identifier. |
| `canonical_symbol` | string | yes | no | Provider-independent symbol. |
| `provider` | string / provider enum value | yes | no | Approved provider identifier. |
| `provider_symbol` | string | yes | no | Provider-native symbol. |
| `timestamp_utc` | UTC timestamp | yes | no | Canonical tick timestamp in UTC. |
| `provider_timestamp` | timestamp or string timestamp | yes | yes | Original provider timestamp. |
| `bid` | decimal | no | yes | Required only for bid/ask feeds. |
| `ask` | decimal | no | yes | Required only for bid/ask feeds. |
| `mid` | decimal | no | yes | May be provider-supplied or derived in a documented stage. |
| `last` | decimal | no | yes | Last traded price when available. |
| `volume` | decimal | no | yes | Provider generic tick volume. |
| `tick_volume` | decimal/integer | no | yes | Tick count or count-like field if provided. |
| `spread` | decimal | no | yes | May be provider-supplied or derived from bid/ask. |
| `quality_status` | string / enum value | yes | no | Must use the Quality Contract values. |
| `source_file` | string/path reference | yes | yes | Immutable source artifact reference where available. |
| `ingestion_job_id` | UUID/string reference | yes | yes | Job reference where a job context exists. |
| `available_at` | UTC timestamp | yes | no | Earliest time the tick can be used downstream. |

### Tick Price Validity Expectations

- A tick must contain at least one price-bearing field among `bid`, `ask`, `mid`, and `last` unless it is marked `rejected` or `missing`.
- If both `bid` and `ask` are present, `bid <= ask` is required unless the record is marked `rejected` or `suspicious`.

## 3. Time Contract

### UTC Canonical Time

UTC is the only canonical time basis for downstream processing, staging, and persistence. Local exchange time and provider-native time may be preserved as metadata, but must not be used as canonical keys.

### Provider Timestamp Handling

- `provider_timestamp` preserves the original provider value and format lineage.
- Normalization to `timestamp_utc` must be deterministic and auditable.
- Ambiguous provider timestamps must be marked with a non-`valid` `quality_status` until resolved.

### Session Timestamp Handling

- Session calendars are future policy inputs, not embedded in this contract.
- Daily, weekly, and monthly boundaries must be generated using an approved session/calendar policy when it exists.
- Until session policy is formalized, providers must not invent market session boundaries.

### DST Handling

- DST transitions must be resolved before records enter canonical UTC form.
- Nonexistent or repeated local timestamps must preserve provider source values and receive appropriate validation status.

### Weekend Gap Handling

- Expected weekend gaps must not automatically be treated as missing data.
- Gap classification depends on asset class, provider coverage, and session/calendar policy.

### Weekly and Monthly Boundary Rules

- Weekly candles must use approved project boundary rules before production aggregation.
- Monthly candles must use approved project boundary rules before production aggregation.
- WO-007 does not implement those aggregation rules; it only requires future implementation to document and enforce them.

### Candle Open-Time vs Close-Time Convention

The canonical candle timestamp convention is candle open time in UTC. A candle covering `10:00:00` through before `10:01:00` has `timestamp_utc = 10:00:00Z` for timeframe `1m`.

`is_complete` becomes true only when the full interval is known to be closed based on provider availability and `data_cutoff_time`.

## 4. Volume Contract

| Field | Meaning | Provider limitation handling |
|---|---|---|
| `volume` | Generic provider volume, if the provider exposes one. | May be null when provider does not expose generic volume. |
| `tick_volume` | Count of ticks or tick-like events. | Common in broker/FX sources; must not be treated as exchange real volume unless documented. |
| `real_volume` | Actual traded volume when available. | May be unavailable for many OTC FX, index, and synthetic instruments. |

Volume fields must remain separate. Future implementations must not silently map tick volume into real volume or real volume into generic volume.

## 5. Quality Contract

Allowed `quality_status` values are:

| Value | Meaning |
|---|---|
| `valid` | Record satisfies canonical validation expectations. |
| `corrected` | Record was corrected by an auditable sanitization rule. |
| `incomplete` | Record lacks completion confirmation or expected provider fields. |
| `duplicate` | Record duplicates another canonical key or source observation. |
| `rejected` | Record failed validation and must not be used as clean data. |
| `suspicious` | Record passes basic checks but is abnormal or requires review. |
| `missing` | Expected record is absent and represented as a gap marker/report item. |

Quality values must be stable across providers. Provider-specific error messages belong in metadata or quality reports, not in new quality status values.

## 6. Nullability Contract

### Candle fields that must never be null

- `asset_id`
- `canonical_symbol`
- `provider`
- `provider_symbol`
- `timeframe`
- `timestamp_utc`
- `open`
- `high`
- `low`
- `close`
- `is_complete`
- `quality_status`
- `available_at`
- `as_of_time`
- `data_cutoff_time`

### Candle fields that may be null

- `provider_timestamp`
- `volume`
- `tick_volume`
- `real_volume`
- `spread`
- `source_file`
- `ingestion_job_id`

### Tick fields that must never be null

- `asset_id`
- `canonical_symbol`
- `provider`
- `provider_symbol`
- `timestamp_utc`
- `quality_status`
- `available_at`

### Tick fields that may be null

- `provider_timestamp`
- `bid`
- `ask`
- `mid`
- `last`
- `volume`
- `tick_volume`
- `spread`
- `source_file`
- `ingestion_job_id`

Provider-specific nulls must be explicit. A provider that does not support a field must emit null with documented provider capability context rather than fabricate values.

## 7. Metadata Contract

Canonical market data records must preserve enough metadata for auditability and reproducibility.

Required metadata concepts:

| Metadata | Required | Purpose |
|---|---:|---|
| `provider` | yes | Provider lineage and source priority review. |
| `provider_symbol` | yes | Source symbol audit. |
| `source_file` | conditional | Raw/staging artifact traceability. |
| `ingestion_job_id` | conditional | Job lifecycle traceability. |
| `checksum_reference` | required at artifact/job level | Verifies immutable raw/staging artifacts. |
| `processing_stage` | required at artifact/job level | Identifies raw, validated, sanitized, staged, loaded, or rejected stages. |
| `contract_version` | yes at batch/artifact level | Identifies the contract used to interpret the data. |

Records may reference checksum and contract version through their source artifact, ingestion job, or staging manifest rather than duplicating those fields on every row.

## 8. Contract Versioning

- Initial version: `market-data-contract-v1.0`.
- Additive nullable fields are backward-compatible when documented.
- Renaming fields, changing canonical time convention, changing quality values, or changing nullability of required fields requires a new major contract version.
- Provider adapters must declare the contract version they emit.
- Staging artifacts must include contract version metadata.
- Database loaders must reject or quarantine unsupported contract versions.

## 9. Validation Rules

This section defines validation expectations only. It does not implement validation logic.

### Timestamp Validity

- UTC fields must be timezone-aware or otherwise unambiguously UTC.
- `available_at >= timestamp_utc` is expected for finalized records unless provider-specific backfill metadata explains otherwise.
- `data_cutoff_time` must not be later than information used to create the record.

### OHLC Consistency

For candles marked `valid` or `corrected`:

- `high >= open`
- `high >= close`
- `high >= low`
- `low <= open`
- `low <= close`
- `open`, `high`, `low`, `close` must be positive where the asset class requires positive prices.

### Bid/Ask Consistency

For ticks marked `valid` or `corrected` where bid and ask exist:

- `bid <= ask`
- `mid`, if derived, should equal the documented midpoint rule.

### Spread Consistency

- Spread must be non-negative where present.
- If bid and ask are present and spread is present, spread must match the documented spread convention.

### Volume Validity

- Volume fields must be non-negative where present.
- Missing unsupported volume fields must remain null, not zero.
- Zero volume is valid only when provider semantics support it.

### Missing Required Fields

- Records missing non-nullable fields must be rejected or quarantined.
- Missing optional fields must be retained as null with provider capability context.

### Provider-Specific Unsupported Fields

- Unsupported fields must be null.
- Unsupported field nulls must not downgrade record quality by themselves when provider capability metadata declares them unsupported.

## Consistency with Approved Architecture

This contract aligns with:

- Phase 2 asset/provider abstraction.
- Phase 3 and CO-004 anti look-ahead architecture.
- Phase 4 schema implementation boundaries.
- Phase 5 provider-independent historical pipeline architecture.

No provider adapter, parser, downloader, database loader, feature calculation, signal generation, or trading logic is implemented by this contract.
