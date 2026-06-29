# Baseline BP-014 - PostgreSQL Connection Adapter Freeze

## Baseline Identifier

`trading_system_baseline_v1_0_BP_014`

## Baseline Date

2026-06-29

## Baseline Source

`trading_system_baseline_v1_0_BP_013_WO_027.zip`

## Included Work Orders

- WO-001 through WO-027, with CO-004, CO-005, CO-013, GF-001, and BP-001 through BP-013 carried forward.
- WO-027 freezes the PostgreSQL Connection Adapter behind the approved Database Session Boundary.

## Included Correction Orders

- CO-004
- CO-005
- CO-013

## Included ADRs

- ADR-001 through ADR-035.
- ADR-035: PostgreSQL Connection Adapter.

## Included Gates

- WO-027: PASS WITH MINOR CHANGES.
- BP-014: BASELINE CREATED.

## Current Test Status

- `275 collected`
- WO-027 direct tests passed.

## Frozen PostgreSQL Connection Adapter Components

- `src/trading_system/database/postgres_adapter.py`
- `src/trading_system/database/postgres_models.py`
- `src/trading_system/database/postgres_events.py`
- `tests/database/test_postgres_connection_adapter.py`
- `docs/phase_26/POSTGRESQL_CONNECTION_ADAPTER.md`
- `docs/adr/ADR-035-postgresql-connection-adapter.md`
- `docs/governance/WO_027_VALIDATION.md`

## Carried-Forward Technical Debt

- Validate later that `password_source_indicator` is not equal to the actual password.
- Document and enforce that `password_source_indicator` is only a source description, not a secret.
- Improve adapter state transition strictness later.
- Continue preventing bypass of the adapter when SQL execution is introduced.
- Production pooling, transaction policy, real optional integration testing, and loader execution remain future work.

## Explicitly Excluded Future Work

- Database Load Plan Executor.
- SQL execution.
- COPY, UPSERT, INSERT, UPDATE, DELETE.
- Transactions.
- Connection pooling policy.
- ORM persistence.
- Schema creation or migrations.
- Provider communication.
- Threading or multiprocessing.
- Trading logic.
