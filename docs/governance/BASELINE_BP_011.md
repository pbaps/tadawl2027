# Baseline BP-011

## Baseline Identifier

`trading_system_baseline_v1_0_BP_011`

## Baseline Date

2026-06-29

## Purpose

BP-011 freezes the approved Archive Integrity Verification layer after WO-024 PASS WITH MINOR CHANGES.

## Included Work Orders

- WO-001 through WO-012 as previously frozen by BP-002.
- WO-013 with CO-013 lifecycle correction.
- WO-014 through WO-016 as frozen by BP-003.
- WO-017 as frozen by BP-004.
- WO-018 as frozen by BP-005.
- WO-019 as frozen by BP-006.
- WO-020 as frozen by BP-007.
- WO-021 as frozen by BP-008.
- WO-022 as frozen by BP-009.
- WO-023 as frozen by BP-010.
- WO-024 Archive Integrity Verification.

## Included Correction Orders

- CO-004
- CO-005
- CO-013

## Included ADRs

- ADR-001 through ADR-032.
- ADR-032 Archive Integrity Verification is included as Stable.

## Included Gates

- WO-024: PASS WITH MINOR CHANGES.
- BP-011: BASELINE CREATED.
- Prior approved gates remain as recorded in `GATE_HISTORY.md`.

## Current Test Status

`239 passed`

## Frozen Archive Integrity Components

- `src/trading_system/download/archive_integrity.py`
- `src/trading_system/download/integrity_models.py`
- `src/trading_system/download/integrity_events.py`
- `tests/download/test_archive_integrity.py`
- `docs/phase_23/ARCHIVE_INTEGRITY_VERIFICATION.md`
- `docs/adr/ADR-032-archive-integrity-verification.md`
- `docs/governance/WO_024_VALIDATION.md`

## Frozen Related Components

- Provider SDK.
- Provider skeletons.
- Provider conformance suite.
- Dukascopy Minimal Adapter.
- Dukascopy Parser Contract.
- Archive Manifest.
- Archive Planning.
- Raw Archive Writer.
- Download Foundation.
- Database Layer.
- Approved Contracts.
- Governance v2.0.

## Carried-Forward Technical Debt

- Replace read-all `read_bytes()` hashing with streaming SHA-256 in a future phase.
- Add explicit tests for `artifact_id` mismatch.
- Add explicit tests for logical reference mismatch.
- Introduce structured `error_category` for integrity failures.
- Object storage verification, manifest persistence, lifecycle hooks, and retention integration remain future work.

## Explicitly Excluded Future Work

- Database loader.
- COPY.
- UPSERT.
- Bulk ingestion.
- Archive lifecycle management.
- Compression.
- Retention.
- Threading or multiprocessing.
- Trading logic.
- WO-025 or later phase work.

## Validation Summary

BP-011 is a governance and packaging baseline only. Protected implementation components were verified unchanged, cache artifacts were removed, and the full test suite completed with `239 passed`.
