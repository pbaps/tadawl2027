
# Baseline BP-003 - Download Foundation Freeze

## Baseline Identifier

`trading_system_baseline_v1_0_BP_003`

## Baseline Date

2026-06-28

## Baseline Source

`trading_system_baseline_v1_0_BP_002_WO_013_CO_013_WO_014_WO_015_WO_016.zip`

## Purpose

BP-003 freezes the approved Download Foundation after WO-013/CO-013, WO-014, WO-015, and WO-016. This baseline is a packaging and governance baseline only. It does not start WO-017 and does not introduce new functionality.

## Included Work Orders

| Work Order | Scope | Gate Status |
|---|---|---|
| WO-013 | Historical Download Job Manager | FAIL, corrected by CO-013 |
| WO-014 | Historical Download Orchestrator | PASS WITH MINOR CHANGES |
| WO-015 | Historical Download Execution Contract | PASS WITH MINOR CHANGES |
| WO-016 | Raw Archive & Artifact Manifest Manager | PASS WITH MINOR CHANGES |

## Included Correction Orders

| Correction Order | Scope | Gate Status |
|---|---|---|
| CO-013 | Prevent cancelled/stale queued jobs from transitioning to running | PASS |

## Included ADRs

| ADR | Decision | Stability |
|---|---|---|
| ADR-021 | Download job lifecycle | Stable |
| ADR-022 | Historical download orchestration | Stable / Provisional |
| ADR-023 | Download execution contract | Stable |
| ADR-024 | Artifact manifest metadata contract | Stable |

## Included Gates

| Gate | Status |
|---|---|
| GATE-WO-013 | FAIL |
| GATE-CO-013 | PASS |
| GATE-WO-014 | PASS WITH MINOR CHANGES |
| GATE-WO-015 | PASS WITH MINOR CHANGES |
| GATE-WO-016 | PASS WITH MINOR CHANGES |
| GATE-BP-003 | BASELINE CREATED |

## Current Test Status

`159 passed`

## Frozen Download-Foundation Components

- `src/trading_system/download/job.py`
- `src/trading_system/download/job_manager.py`
- `src/trading_system/download/job_state.py`
- `src/trading_system/download/job_events.py`
- `src/trading_system/download/job_queue.py`
- `src/trading_system/download/orchestrator.py`
- `src/trading_system/download/provider_selector.py`
- `src/trading_system/download/orchestrator_events.py`
- `src/trading_system/download/execution_contract.py`
- `src/trading_system/download/execution_status.py`
- `src/trading_system/download/execution_errors.py`
- `src/trading_system/download/archive_manifest.py`
- `src/trading_system/download/archive_layout.py`
- `src/trading_system/download/checksum.py`
- `src/trading_system/download/artifact_validator.py`
- Related tests under `tests/download/`
- Related documentation under `docs/phase_12/` through `docs/phase_15/`
- ADR-021 through ADR-024

## Protected Components Verified Unchanged by BP-003

- Provider SDK
- Provider skeletons
- SQLAlchemy models
- Alembic migrations
- Configs
- Approved contracts

## Carried-Forward Technical Debt

No new technical debt is introduced by BP-003. Existing carried-forward debt remains documented in `TECHNICAL_DEBT.md`, including future work for provider verification, session/calendar policy, real provider communication, downloader execution, archive writing, persistence, scheduling, distributed execution, parsing, and database loading.

## Explicitly Excluded

- WO-017 or later phase work
- Download worker implementation
- Provider communication
- HTTP calls
- Filesystem archive writes
- CSV or Parquet parsing
- PostgreSQL loading
- Threading or multiprocessing
- Trading logic
