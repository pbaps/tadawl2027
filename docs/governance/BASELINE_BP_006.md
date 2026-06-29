# Baseline BP-006

## Baseline Identifier

`trading_system_baseline_v1_0_BP_006`

## Baseline Date

2026-06-28

## Baseline Source

`trading_system_baseline_v1_0_BP_005_WO_019.zip`

## Included Work Orders

- WO-001 through WO-019, with WO-019 included as the latest approved Provider Contract Conformance Test Suite.

## Included Correction Orders

- CO-004
- CO-005
- CO-013

## Included ADRs

- ADR-001 through ADR-027
- Latest included ADR: `ADR-027-provider-conformance-suite.md`

## Included Gates

- WO-019: PASS WITH MINOR CHANGES
- BP-006: BASELINE CREATED
- Earlier gate statuses remain as recorded in `GATE_HISTORY.md`.

## Current Test Status

```text
189 passed
```

## Frozen Provider-Conformance Components

- `src/trading_system/providers/conformance.py`
- `src/trading_system/providers/conformance_rules.py`
- `tests/providers/test_provider_conformance.py`
- `docs/phase_18/PROVIDER_CONFORMANCE_TEST_SUITE.md`
- `docs/adr/ADR-027-provider-conformance-suite.md`
- `docs/governance/WO_019_VALIDATION.md`

## Frozen Project Components

- Governance v2.0
- Provider SDK
- Provider skeletons
- Provider Conformance Suite
- Download Foundation
- Worker Skeleton
- Execution Bridge
- Database Layer
- Approved contracts

## Carried-Forward Technical Debt

- TD-001 through TD-007 remain carried forward.
- TD-BP-005-001 through TD-BP-005-003 remain carried forward from AO-018.
- TD-BP-006-001: add more failure tests for `resolve_symbol`.
- TD-BP-006-002: add more failure tests for `resolve_timeframe`.
- TD-BP-006-003: keep documentation explicit that full conformance is required for production adapters, not incomplete skeletons.

## Explicitly Excluded Future Work

- Dukascopy real downloader
- Provider communication
- HTTP clients
- Filesystem writes or archive writing
- CSV or Parquet parsing
- PostgreSQL loading
- Threading or multiprocessing
- Trading logic
- WO-020 or any later phase

## Validation Summary

BP-006 is a governance and packaging baseline only. Protected implementation components were verified unchanged, cache artifacts were removed, and the full test suite completed with `189 passed`.
