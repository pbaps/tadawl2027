# Baseline BP-005

## Baseline Identifier

`trading_system_baseline_v1_0_BP_005`

## Baseline Date

2026-06-28

## Purpose

Freeze the approved Provider Execution Bridge layer after WO-018, on top of BP-004.

## Included Work Orders

- WO-001 through WO-012 as frozen by BP-002.
- WO-013 corrected by CO-013.
- WO-014 Historical Download Orchestrator.
- WO-015 Historical Download Execution Contract.
- WO-016 Raw Archive & Artifact Manifest Manager.
- WO-017 Historical Download Worker Skeleton.
- WO-018 Provider Execution Bridge.

## Included Correction Orders

- CO-004.
- CO-005.
- CO-013.

## Included ADRs

- ADR-001 through ADR-026.

## Included Gates

- WO-018: PASS WITH MINOR CHANGES.
- BP-005: BASELINE CREATED.
- Prior gate statuses remain as recorded in `GATE_HISTORY.md`.

## Current Test Status

```text
178 passed
```

## Frozen Execution Bridge Components

- `src/trading_system/download/execution_bridge.py`
- `src/trading_system/download/execution_bridge_events.py`
- `tests/download/test_execution_bridge.py`
- `docs/phase_17/PROVIDER_EXECUTION_BRIDGE.md`
- `docs/adr/ADR-026-provider-execution-bridge.md`
- `docs/governance/WO_018_VALIDATION.md`

## Frozen Broader Components

- Download Foundation.
- Historical Download Worker Skeleton.
- Provider Execution Bridge.
- Provider SDK and provider skeletons.
- Database Layer.
- Approved contracts.
- Governance v2.0.

## Carried-Forward Technical Debt

- TD-BP-005-001: execution bridge unexpected exception mapping review.
- TD-BP-005-002: explicit artifact format instead of URI inference.
- TD-BP-005-003: clarify that `artifact.uri` is a logical artifact reference, not a filesystem IO path.
- Earlier carried-forward debt remains in `TECHNICAL_DEBT.md`.

## Explicitly Excluded Future Work

- Provider Contract Conformance Test Suite.
- Real provider communication.
- Download execution.
- HTTP clients.
- Filesystem writes or archive writing.
- CSV or Parquet parsing.
- PostgreSQL loading.
- Threading, multiprocessing, or distributed execution.
- Trading logic, feature engineering, or signal generation.

## Validation Summary

BP-005 is a governance and baseline packaging task only. Protected implementation areas were checksum-validated as unchanged, and the full test suite passed with `178 passed`.
