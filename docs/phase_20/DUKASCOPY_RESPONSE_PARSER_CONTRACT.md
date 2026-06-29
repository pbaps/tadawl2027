# Phase 20 – Dukascopy Response Parser Contract

## Scope

WO-021 introduces the Dukascopy response parser contract. The parser accepts structured raw Dukascopy response payloads and normalizes them into immutable internal parser models.

This phase does **not** implement database loading, archive writing, CSV export, Parquet export, feature generation, signal generation, retry behavior, provider communication, or live network calls.

## Parser Responsibilities

The parser is responsible for:

- validating top-level payload structure;
- validating required metadata;
- validating the supported response format;
- validating required raw record fields;
- normalizing timestamps to timezone-aware UTC;
- preserving raw record fields without market-data calculations;
- returning immutable parser models;
- raising provider SDK-compatible parser errors.

## Supported Input Contract

The current WO-021 parser supports the structured format:

```text
dukascopy_minimal_json_v1
```

Payloads may be provided as a mapping or UTF-8 JSON bytes. This is a controlled parser contract for the minimal Dukascopy path. It is not a complete Dukascopy binary parser and is not a production historical data parser.

## Required Payload Fields

- `format`
- `provider`
- `symbol`
- `timeframe`
- `metadata`
- `records`

## Required Record Fields

- `timestamp_utc`
- `open`
- `high`
- `low`
- `close`

The parser performs structural validation only. It does not validate trading semantics such as OHLC consistency, spread correctness, session boundaries, or volume meaning.

## Parser Models

Implemented immutable models:

- `DukascopyPayloadMetadata`
- `DukascopyRawRecord`
- `ParsedDukascopyResponse`

The models preserve provider, symbol, timeframe, payload metadata, raw records, and parsing timestamp.

## Error Contract

Dukascopy parser errors inherit from the provider SDK `DataFormatError` hierarchy:

- `DukascopyParserError`
- `InvalidDukascopyPayloadError`
- `UnsupportedDukascopyFormatError`
- `MissingDukascopyFieldError`
- `MalformedDukascopyResponseError`

Provider-specific parser errors are local implementation details. The cross-provider contract boundary remains the Provider SDK error hierarchy.

## Security and Metadata Rules

`source_request_url` is treated as audit metadata and must never contain secrets, credentials, API keys, tokens, account identifiers, or passwords. WO-021 adds structural rejection for common secret query markers.

## Explicit Non-Scope

- Complete Dukascopy binary response parsing
- CSV parsing
- Parquet parsing
- Tick parsing
- Archive writing
- Filesystem writes
- PostgreSQL loading
- Feature computation
- Signal generation
- Trading logic
- Provider communication
- Live network calls

## Validation

WO-021 validation is documented in `docs/governance/WO_021_VALIDATION.md`.
