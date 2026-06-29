# Baseline BP-009

## Baseline Identifier

`trading_system_baseline_v1_0_BP_009`

## Baseline Date

2026-06-28

## Baseline Source

`trading_system_baseline_v1_0_BP_008_WO_022.zip`

## Purpose

BP-009 freezes the approved Raw Archive Write Planning Layer after WO-022 PASS WITH MINOR CHANGES. It is the official reference baseline before any future WO-023 work.

## Included Work Orders

- WO-001 through WO-022, with WO-022 included as approved.
- GF-001 Governance v2.0.
- BP-001 through BP-008 as prior baselines.

## Included Correction Orders

- CO-004
- CO-005
- CO-013

## Included ADRs

- ADR-001 through ADR-030.
- ADR-030: Archive Write Planning — Stable.

## Included Gates

| Gate | Status |
|---|---|
| GATE-WO-022 | PASS WITH MINOR CHANGES |
| GATE-BP-009 | BASELINE CREATED |

Earlier gate history remains authoritative in `GATE_HISTORY.md`.

## Current Test Status

```text
221 passed
```

## Frozen Archive Planning Components

- `src/trading_system/download/archive_write_plan.py`
- `src/trading_system/download/archive_write_planner.py`
- `src/trading_system/download/archive_write_events.py`
- `tests/download/test_archive_write_planner.py`
- `docs/phase_21/RAW_ARCHIVE_WRITE_PLANNING.md`
- `docs/adr/ADR-030-archive-write-planning.md`
- `docs/governance/WO_022_VALIDATION.md`

The frozen archive planning layer is metadata-only. It converts provider artifact metadata, parser output, and archive manifests into immutable logical write plans. It does not perform archive writing, filesystem IO, directory creation, checksum calculation, compression, PostgreSQL loading, provider communication, retry behavior, threading, multiprocessing, or trading logic.

## Carried-Forward Technical Debt

- TD-WO-022-001: Archive writer execution remains future work.
- TD-BP-009-001: Introduce a provider-neutral parsed response interface in a future phase.
- TD-BP-009-002: Enrich `ArchiveWritePlanningFailed` with error category metadata.
- TD-BP-009-003: Continue preventing logical references from becoming filesystem paths without explicit implementation phases.

## Explicitly Excluded Future Work

- Archive writing.
- Filesystem IO.
- Checksum calculation.
- Compression.
- PostgreSQL loading.
- Bulk pipeline execution.
- Retry engine.
- Threading.
- Multiprocessing.
- Trading logic.
- WO-023 or any later phase work.

## Validation Summary

BP-009 is a governance and packaging baseline only. Protected implementation components were verified unchanged, cache artifacts were removed, and the full test suite completed with `221 passed`.
