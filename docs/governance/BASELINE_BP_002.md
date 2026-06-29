# Baseline BP-002

## Baseline Identifier

`trading_system_baseline_v1_0_BP_002`

## Baseline Date

2026-06-28

## Purpose

BP-002 freezes the complete approved Provider Layer after successful approval of WO-009, WO-010, WO-011, and WO-012. It is the official reference baseline before any future WO-013 work.

## Included Work Orders and Governance Items

| Item | Status | Included Scope |
|---|---|---|
| WO-001 | PASS | Project foundation |
| WO-002 | PASS WITH MINOR CHANGES | Phase 2A asset/data-source architecture |
| WO-003 | PASS WITH MINOR CHANGES | Phase 2B official asset universe |
| WO-004 | PASS WITH MINOR CHANGES | Phase 3 database architecture |
| CO-004 | PASS WITH MINOR CHANGES | Phase 3 architecture refinements |
| WO-005 | FAIL | Initial schema implementation superseded by CO-005 |
| CO-005 | PASS | Corrected SQLAlchemy/Alembic schema implementation |
| GF-001 | PASS | Governance v2.0 |
| WO-006 | PASS WITH MINOR CHANGES | Historical data pipeline architecture |
| WO-007 | PASS WITH MINOR CHANGES | Canonical market data contract |
| WO-008 | PASS WITH MINOR CHANGES | Provider interface contracts |
| WO-009 | PASS WITH MINOR CHANGES | Shared Provider SDK Foundation |
| WO-010 | PASS WITH MINOR CHANGES | Dukascopy adapter skeleton |
| WO-011 | PASS WITH MINOR CHANGES | MetaTrader 5 adapter skeleton |
| WO-012 | PASS WITH MINOR CHANGES | Yahoo Finance adapter skeleton |

## Included ADRs

| ADR | Title | Stability |
|---|---|---|
| ADR-001 | UTC everywhere | Stable |
| ADR-002 | Canonical historical timeframe = 1m | Stable |
| ADR-003 | Provider abstraction | Stable |
| ADR-004 | Raw data immutability | Stable |
| ADR-005 | Asset universe strategy | Stable |
| ADR-006 | Database schema separation | Stable |
| ADR-007 | Anti look-ahead fields | Stable |
| ADR-008 | Feature lineage | Stable |
| ADR-009 | Alembic explicit migrations | Stable |
| ADR-010 | Historical pipeline provider adapters | Stable |
| ADR-011 | Raw archive and staging files | Stable |
| ADR-012 | Idempotent download jobs | Stable |
| ADR-013 | Provider-independent error taxonomy | Stable |
| ADR-014 | Canonical market data contract | Stable |
| ADR-015 | Provider interface contract | Stable |
| ADR-016 | Provider capability model | Stable |
| ADR-017 | Provider SDK foundation | Stable |
| ADR-018 | Dukascopy adapter skeleton | Provisional |
| ADR-019 | MetaTrader 5 adapter skeleton | Provisional |
| ADR-020 | Yahoo Finance adapter skeleton | Provisional |

## Included Gates

All gates through WO-012 are reflected in `GATE_HISTORY.md`. WO-006 through WO-012 are recorded as `PASS WITH MINOR CHANGES`.

## Current Test Status

```text
113 passed
```

## Frozen Architectural Components

- Governance v2.0 documents.
- Asset and data-source architecture.
- Official asset universe configuration.
- Database architecture and schema implementation.
- Explicit Alembic initial migration.
- Historical pipeline architecture.
- Canonical market data contract.
- Provider interface and capability contracts.
- Shared Provider SDK Foundation.
- Dukascopy adapter skeleton.
- MetaTrader 5 adapter skeleton.
- Yahoo Finance adapter skeleton.

## Protected Areas Verified Unchanged During BP-002 Correction

- `src/`
- `tests/`
- `alembic/`
- `configs/`

## Out of Scope

BP-002 does not include WO-013, provider communication, data downloaders, parsing, database loading, feature computation, signal generation, or trading logic.
