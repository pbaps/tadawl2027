# Phase 2A - Data Source & Asset Architecture

## Scope

Phase 2A defines asset and data-source architecture only. It does not implement historical downloading, external API connections, MT5/Yahoo/Dukascopy integrations, database tables, ingestion pipelines, trading logic, backtesting, or statistical models.

## Core decisions

1. **Configuration-first provider model**: providers are represented as configuration entries, not hardcoded runtime integrations.
2. **Canonical historical timeframe**: `1m` is the canonical historical bar timeframe when available.
3. **Complete derived timeframe set**: `5m`, `15m`, `1h`, `4h`, `1d`, `1w`, and `1mo` are defined as derived timeframes.
4. **Aggregation is architectural only**: aggregation rules are documented, but no runtime aggregation is implemented in Phase 2A.
5. **Feasibility before ingestion**: every asset/provider/timeframe combination must have a feasibility status before any future collection work begins.
6. **Provider priority is configuration-driven**: selection uses global priority, asset-class overrides, and asset-level overrides.
7. **CFTC mapping is explicit and conservative**: every asset carries one of `mapped`, `unmapped`, or `not_applicable`; placeholder codes are forbidden.

## Asset universe model

The architecture supports these asset classes:

- Forex
- Crypto
- Metals
- US Stocks
- US Sector ETFs
- Non-US ETFs/Stocks
- Energy Assets
- Bonds
- Currency Indexes

The current configuration intentionally contains only a minimal example asset to validate structure. It is not a complete production universe and is not a volatility ranking.

## Provider capability model

Each provider configuration includes:

- historical support
- live support
- supported asset classes
- supported timeframes
- minute history availability
- tick availability
- historical depth
- rate limits
- authentication requirements
- retry requirements for future ingestion design

The model includes Dukascopy, MetaTrader 5, and Yahoo Finance as configurable providers. Limitations are not hardcoded; they must be verified and recorded in configuration before ingestion phases.

## Canonical timeframe strategy

The canonical historical timeframe is:

```text
1m
```

The required derived timeframes are:

```text
5m, 15m, 1h, 4h, 1d, 1w, 1mo
```

Aggregation rules are documented for future use:

- `open`: first canonical bar open in interval
- `high`: maximum high in interval
- `low`: minimum low in interval
- `close`: last canonical bar close in interval
- `volume`: sum where volume exists; null where unavailable or not meaningful
- `timestamp`: interval start timestamp in UTC

Daily, weekly, and monthly aggregation require a future session/calendar policy. Phase 2A does not implement aggregation.

## Data Source Feasibility Matrix

The matrix is designed as:

```text
asset -> provider -> timeframe
```

Each provider/timeframe entry supports:

- `available`
- `partially_available`
- `unavailable`
- `requires_paid_provider`

Each entry also allows `remarks` so uncertainty, provider limitations, future paid-provider requirements, or broker-specific notes can be documented without changing the schema.

## Source priority policy

The policy is not global-only. It supports three levels:

1. `global_priority`
2. `asset_class_priority_overrides`
3. `asset_priority_overrides`

The configured default historical priority is:

1. Dukascopy
2. MetaTrader 5
3. Yahoo Finance

Fallback behavior is `next_provider`. Provider selection remains configuration-driven.

## CFTC strategy

CFTC codes must never be invented. If a verified official CFTC Commodity Code is not known, the asset must use:

```yaml
status: "unmapped"
code: null
```

Placeholder values such as `PLACEHOLDER_DO_NOT_TRADE`, `TODO`, `TBD`, or `UNKNOWN` are invalid.

## Validation scope

Validation is limited to static configuration consistency:

- duplicated asset identifiers
- duplicated provider symbols
- invalid timeframe definitions
- missing required derived timeframes
- missing required providers
- unsupported provider references
- asset/provider/timeframe feasibility structure
- invalid feasibility statuses
- missing canonical timeframe
- invalid provider priority configuration
- invalid CFTC mapping states
- forbidden placeholder CFTC codes

## Out of scope

- downloading data
- connecting to external APIs
- creating database schema
- ingestion orchestration
- MT5 integration
- Yahoo Finance integration
- Dukascopy integration
- trading or statistical modeling
- PostgreSQL connection or schema creation
