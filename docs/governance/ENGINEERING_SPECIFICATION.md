# Engineering Specification

## Governance Version

Governance v2.0

## Project Objectives

`trading_system` is an architecture-first statistical trading system project. The approved baseline establishes a controlled foundation for asset metadata, provider metadata, PostgreSQL schema implementation, and future data/feature/signal workflows.

The project objectives are:

- maintain a reviewable and gated engineering process;
- preserve clear separation between architecture, schema implementation, ingestion, feature generation, signal generation, and trading execution;
- support multiple asset classes and provider abstractions without structural redesign;
- ensure reproducibility, auditability, and anti look-ahead controls before trading logic is introduced;
- keep approved documentation as the source of truth for future implementation work.

## Engineering Principles

- Work proceeds only through approved Work Orders, Correction Orders, Governance Foundation tasks, or Project Manager directives.
- Every phase requires an Auditor Review and a formal Gate decision before dependent work begins.
- Approved documentation outranks prompts and ad hoc implementation choices.
- Changes must be minimal, traceable, and scoped to the active order.
- Architecture changes must be documented before implementation changes.
- Runtime provider access, data ingestion, feature computation, signal generation, and trading logic are forbidden until explicitly approved.

## Coding Standards

- Python source code uses `src/trading_system` as the package root.
- SQLAlchemy code must use SQLAlchemy 2.x declarative conventions.
- Database schema names, relationships, constraints, and indexes must follow the approved Phase 3 and Phase 4 design.
- Alembic migrations must be explicit, deterministic, and reviewable.
- Application code must not be modified by governance-only work unless a future approved order explicitly authorizes it.
- Configuration-first design is preferred for asset/provider metadata and feasibility information.

## Architecture Principles

- UTC is required for persisted temporal data.
- The canonical historical timeframe is `1m`.
- Raw historical market data is immutable.
- Clean, derived, and live market data are separated by logical schema and responsibility.
- Provider capability, symbol, priority, and feasibility information remains separate from provider integration code.
- Signals must preserve feature lineage.
- Feature and signal records must include anti look-ahead metadata where approved: `available_at`, `as_of_time`, and `data_cutoff_time`.
- PostgreSQL logical schemas are separated by domain: `ref`, `market_raw`, `market_clean`, `market_live`, `ingestion`, `quality`, `features`, `signals`, `audit`, and `config`.
- Historical data pipeline architecture must preserve provider independence, raw archive immutability, idempotency, auditability, and recoverability.

## Testing Standards

- Tests must verify architecture and metadata behavior appropriate to the active phase.
- Phase 4 baseline validation is metadata-focused and must not use SQLite as a substitute for PostgreSQL.
- Tests must prevent regression of explicit Alembic migration requirements.
- Tests must verify feature lineage constraints and anti look-ahead fields where relevant.
- Current baseline expected result: `113 passed`.

## Documentation Standards

- Every major decision must be captured by an ADR.
- ADRs must contain Status, Context, Decision, Consequences, and Stability.
- Gate decisions must be recorded in `GATE_HISTORY.md`.
- Carried-forward work must be recorded in `TECHNICAL_DEBT.md`.
- Requirements must trace from requirement to ADR, Work Order, tests, and Gate.
- Documentation-only governance work must not alter application code, schemas, SQLAlchemy models, or Alembic migrations.
