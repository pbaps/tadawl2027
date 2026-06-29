# WO-021 Validation – Dukascopy Response Parser Contract

## Scope

WO-021 implements only the Dukascopy response parser contract.

## Files Added

- `src/trading_system/providers/dukascopy/parser.py`
- `src/trading_system/providers/dukascopy/parser_models.py`
- `src/trading_system/providers/dukascopy/parser_errors.py`
- `tests/providers/test_dukascopy_parser.py`
- `docs/phase_20/DUKASCOPY_RESPONSE_PARSER_CONTRACT.md`
- `docs/adr/ADR-029-dukascopy-parser-contract.md`
- `docs/governance/WO_021_VALIDATION.md`

## Forbidden Scope Checks

Validated that WO-021 does not add:

- database loading;
- archive writing;
- CSV export;
- Parquet export;
- feature generation;
- signal generation;
- trading logic;
- retry engine;
- provider communication;
- live network calls.

## Parser Validation Coverage

Tests cover:

- valid mapping payload parsing;
- valid UTF-8 JSON bytes payload parsing;
- malformed payload rejection;
- missing payload fields;
- missing record fields;
- unsupported response format;
- provider mismatch;
- record-count mismatch;
- non-UTC and unsorted timestamps;
- immutable parser models;
- source request URL secret marker rejection;
- forbidden runtime tokens in parser modules.

## Test Result

```text
212 passed
```

## Governance Result

WO-021 follows Governance v2.0 and adds ADR-029 as a provisional architecture decision.
