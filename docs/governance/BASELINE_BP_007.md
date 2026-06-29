# Baseline BP-007

## Baseline Identifier

`trading_system_baseline_v1_0_BP_007`

## Baseline Date

2026-06-28

## Baseline Source

`trading_system_baseline_v1_0_BP_006_WO_020.zip`

## Purpose

BP-007 freezes the approved Dukascopy Minimal Historical Download Adapter after WO-020 PASS WITH MINOR CHANGES. It is the official reference baseline before any future WO-021 work.

## Included Work Orders

- WO-001 through WO-020, with WO-020 included as approved.
- GF-001 Governance v2.0.
- BP-001 through BP-006 as prior baselines.

## Included Correction Orders

- CO-004
- CO-005
- CO-013

## Included ADRs

- ADR-001 through ADR-028.
- ADR-028: Dukascopy Minimal Historical Download — Provisional.

## Included Gates

| Gate | Status |
|---|---|
| GATE-WO-020 | PASS WITH MINOR CHANGES |
| GATE-BP-007 | BASELINE CREATED |

Earlier gate history remains authoritative in `GATE_HISTORY.md`.

## Current Test Status

```text
198 passed
```

## Frozen Dukascopy Minimal Adapter Components

- `src/trading_system/providers/dukascopy/client.py`
- `src/trading_system/providers/dukascopy/errors.py`
- `src/trading_system/providers/dukascopy/adapter.py`
- `tests/providers/test_dukascopy_minimal_download.py`
- `docs/phase_19/DUKASCOPY_MINIMAL_DOWNLOAD.md`
- `docs/adr/ADR-028-dukascopy-minimal-download.md`
- `docs/governance/WO_020_VALIDATION.md`

The frozen implementation remains minimal and controlled: injected transport, request construction, metadata-only artifact response, mocked tests, and provider SDK exception mapping.

## Carried-Forward Technical Debt

- TD-WO-020-001: Dukascopy minimal download is not production complete.
- TD-BP-007-001: Stale Dukascopy WO-010 wording cleanup.
- TD-BP-007-002: Clarify Dukascopy-specific errors versus base provider exceptions.
- TD-BP-007-003: Document that `source_request_url` must never contain secrets.

## Explicitly Excluded Future Work

- Response parser.
- CSV parsing.
- Binary parsing.
- Tick parsing.
- Archive writing.
- Filesystem writes.
- PostgreSQL loading.
- Bulk download.
- Retry engine.
- Threading.
- Multiprocessing.
- Trading logic.
- WO-021 or any later phase work.

## Validation Summary

BP-007 is a governance and packaging baseline only. Protected implementation components were verified unchanged, cache artifacts were removed, and the full test suite completed with `198 passed`.
