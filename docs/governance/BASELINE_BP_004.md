# Baseline BP-004

## Baseline Identifier

`trading_system_baseline_v1_0_BP_004`

## Baseline Date

2026-06-28

## Purpose

BP-004 freezes the Execution Foundation after approval of BP-003 and WO-017. This is a packaging, governance, and documentation-cleanup baseline only. It does not start WO-018 and does not introduce new functionality.

## Included Work Orders

- WO-001 through WO-012 as included by previous approved baselines.
- WO-013 Historical Download Job Manager, resolved by CO-013.
- WO-014 Historical Download Orchestrator.
- WO-015 Historical Download Execution Contract.
- WO-016 Raw Archive & Artifact Manifest Manager.
- WO-017 Historical Download Worker Skeleton.

## Included Correction Orders

- CO-004 database architecture refinements.
- CO-005 database schema implementation corrections.
- CO-013 Historical Download Job Manager lifecycle correction.

## Included ADRs

- ADR-001 through ADR-025.
- ADR-025 records the Historical Download Worker Skeleton decision and is included as a Stable decision.

## Included Gates

- GATE-WO-001 through GATE-WO-017.
- GATE-CO-004, GATE-CO-005, and GATE-CO-013.
- GATE-BP-001, GATE-BP-002, GATE-BP-003, and GATE-BP-004.
- GATE-GF-001.

## Current Test Status

```text
170 passed
```

## Frozen Execution-Foundation Components

- Download Job Manager and corrected lifecycle behavior.
- Download Orchestrator and static provider selection/reservation model.
- Download Execution Contract objects.
- Raw Archive and Artifact Manifest metadata layer.
- Historical Download Worker Skeleton lifecycle management.
- Provider SDK Foundation.
- Dukascopy, MT5, and Yahoo provider skeletons.
- Database schema models and explicit Alembic migration.
- Governance v2.0 documentation and ADR set through ADR-025.

## Protected Components Verified Unchanged During BP-004

- Provider SDK.
- Provider skeletons.
- SQLAlchemy models.
- Alembic migrations.
- Configs.
- Approved contracts.
- Download foundation implementation components, except documentation-only clarification outside runtime behavior.

## Carried-Forward Technical Debt

The following debt remains carried forward from previous approved phases:

- Formal session/calendar policy for weekly and monthly aggregation.
- Actual provider data availability verification.
- Official CFTC commodity code mapping completion.
- Physical PostgreSQL partitioning implementation.
- Retention policy enforcement.
- Live PostgreSQL migration validation.
- Governance automation.

No new technical debt was introduced by BP-004.

## Explicitly Excluded Future Work

- Provider Execution Bridge.
- Provider communication.
- Downloader implementation.
- HTTP clients.
- Filesystem writes or archive writing.
- CSV or Parquet parsing.
- PostgreSQL loading.
- Worker pools, thread pools, process pools, retry schedulers, or distributed execution.
- Trading logic, feature computation, and signal generation.
- WO-018 or any later phase work.
