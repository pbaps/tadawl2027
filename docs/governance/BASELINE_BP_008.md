# Baseline BP-008

## Baseline Identifier

`trading_system_baseline_v1_0_BP_008`

## Baseline Date

2026-06-28

## Baseline Source

`trading_system_baseline_v1_0_BP_007_WO_021.zip`

## Purpose

BP-008 freezes the approved Dukascopy Parser layer after WO-021 PASS WITH MINOR CHANGES. It is the official reference baseline before any future WO-022 work.

## Included Work Orders

- WO-001 through WO-021, with WO-021 included as approved.
- GF-001 Governance v2.0.
- BP-001 through BP-007 as prior baselines.

## Included Correction Orders

- CO-004
- CO-005
- CO-013

## Included ADRs

- ADR-001 through ADR-029.
- ADR-029: Dukascopy Response Parser Contract — Provisional.

## Included Gates

| Gate | Status |
|---|---|
| GATE-WO-021 | PASS WITH MINOR CHANGES |
| GATE-BP-008 | BASELINE CREATED |

Earlier gate history remains authoritative in `GATE_HISTORY.md`.

## Current Test Status

```text
212 passed
```

## Frozen Dukascopy Parser Components

- `src/trading_system/providers/dukascopy/parser.py`
- `src/trading_system/providers/dukascopy/parser_models.py`
- `src/trading_system/providers/dukascopy/parser_errors.py`
- `tests/providers/test_dukascopy_parser.py`
- `docs/phase_20/DUKASCOPY_RESPONSE_PARSER_CONTRACT.md`
- `docs/adr/ADR-029-dukascopy-parser-contract.md`
- `docs/governance/WO_021_VALIDATION.md`

The frozen parser implementation is structural only: it validates controlled payload shape, required metadata, supported format, timestamp consistency, and immutable parser models. It does not perform semantic OHLC validation, archive writing, filesystem writes, CSV/Parquet export, PostgreSQL loading, bulk pipeline execution, retry behavior, threading, multiprocessing, or trading logic.

## Carried-Forward Technical Debt

- TD-WO-021-001: Dukascopy parser is not production complete.
- TD-BP-008-001: Decide whether `metadata.contract_version` must be explicitly required.
- TD-BP-008-002: Keep Dukascopy package documentation aligned with parser existence and scope.
- TD-BP-008-003: Semantic OHLC validation remains deferred to a later phase.

## Explicitly Excluded Future Work

- Archive writer.
- Filesystem writes.
- CSV export.
- Parquet export.
- PostgreSQL loading.
- Semantic OHLC validation.
- Bulk pipeline.
- Retry engine.
- Threading.
- Multiprocessing.
- Trading logic.
- WO-022 or any later phase work.

## Validation Summary

BP-008 is a governance and packaging baseline only. Protected implementation components were verified unchanged, cache artifacts were removed, and the full test suite completed with `212 passed`.
