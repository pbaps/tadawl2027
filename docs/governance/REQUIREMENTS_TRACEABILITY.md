# Requirements Traceability

| Requirement | ADR | Work Order / Correction Order | Tests | Gate |
|---|---|---|---|---|
| Persisted temporal data must use UTC semantics. | ADR-001 | WO-004, CO-004, WO-005 | `tests/test_database_schema_phase4.py` timestamp validations | GATE-CO-005 |
| Canonical historical timeframe must be `1m`. | ADR-002 | WO-002, WO-003 | `tests/test_asset_architecture.py` timeframe validations | GATE-WO-002 |
| Provider abstraction must support configurable providers and future extension. | ADR-003 | WO-002, WO-003 | `tests/test_asset_architecture.py` provider/capability validations | GATE-WO-003 |
| Raw market data must remain immutable and separate from clean/derived layers. | ADR-004 | WO-004, WO-005 | `tests/test_database_architecture.py`, `tests/test_database_schema_phase4.py` schema separation checks | GATE-CO-005 |
| Official asset universe must be configuration-driven and populated across approved asset classes. | ADR-005 | WO-002, WO-003 | `tests/test_asset_architecture.py` class/count/uniqueness validations | GATE-WO-003 |
| PostgreSQL domains must use approved logical schema separation. | ADR-006 | WO-004, WO-005 | `tests/test_database_architecture.py`, `tests/test_database_schema_phase4.py` schema/entity validations | GATE-CO-005 |
| Feature and signal architecture must prevent look-ahead bias. | ADR-007 | CO-004, WO-005 | `tests/test_database_architecture.py`, `tests/test_database_schema_phase4.py` anti look-ahead validations | GATE-CO-005 |
| Signals must preserve lineage to exactly one feature reference per row. | ADR-008 | CO-004, CO-005 | `tests/test_database_schema_phase4.py` signal lineage checks | GATE-CO-005 |
| Alembic migrations must be explicit, deterministic, and reviewable. | ADR-009 | WO-005, CO-005 | `tests/test_database_schema_phase4.py` migration quality checks | GATE-CO-005 |
| Governance documents must remain consistent and versioned. | Governance v2.0 | BP-001, GF-001 | Documentation consistency review; no application-code test changes required | GATE-GF-001 PASS |

| Historical pipeline must remain provider-independent. | ADR-010 | WO-006 | Documentation validation; current full test baseline `113 passed` | GATE-WO-006 |
| Raw provider artifacts must be immutable and separated from processed/staging outputs. | ADR-011, ADR-004 | WO-006 | Documentation validation; current full test baseline `113 passed` | GATE-WO-006 |
| Historical download jobs must be reproducible, idempotent, and recoverable. | ADR-012 | WO-006 | Documentation validation; current full test baseline `113 passed` | GATE-WO-006 |
| Provider errors must be normalized for audit and recovery behavior. | ADR-013 | WO-006 | Documentation validation; current full test baseline `113 passed` | GATE-WO-006 |
| Historical pipeline architecture must not implement downloaders, parsing, database loading, or trading logic. | Governance v2.0, ADR-010, ADR-011, ADR-012, ADR-013 | WO-006 | Scope validation and checksum validation | GATE-WO-006 |
| Canonical candle and tick records must be provider-independent and contract-first. | ADR-014 | WO-007 | Documentation validation; current full test baseline `113 passed` | GATE-WO-007 |
| Market data timestamps, nullability, quality status, and audit metadata must be standardized before adapter implementation. | ADR-014, ADR-001, ADR-007, ADR-010 | WO-007 | Contract consistency validation; current full test baseline `113 passed` | GATE-WO-007 |
| WO-007 must not implement provider adapters, parsing, database loading, feature computation, signal generation, or trading logic. | Governance v2.0, ADR-014 | WO-007 | Scope validation and checksum validation | GATE-WO-007 |


## WO-008 Provider Interface Contract Traceability

| Requirement | ADR | Work Order | Tests / Validation | Gate |
|---|---|---|---|---|
| Provider adapters must expose a common provider-independent contract. | ADR-015 | WO-008 | `WO_008_VALIDATION.md`; current tests `113 passed` | GATE-WO-008 |
| Provider capabilities must be declared as data, not provider-specific pipeline branches. | ADR-016 | WO-008 | `WO_008_VALIDATION.md`; documentation consistency validation | GATE-WO-008 |
| Symbol and timeframe resolution must produce auditable unsupported/ambiguous outcomes. | ADR-015, ADR-016 | WO-008 | `PROVIDER_INTERFACE_CONTRACT.md`; governance validation | GATE-WO-008 |
| Retry ownership must remain centralized in the pipeline job manager. | ADR-015 | WO-008 | `PROVIDER_INTERFACE_CONTRACT.md`; Phase 5 consistency validation | GATE-WO-008 |
| Future providers must be addable without changing pipeline, validation, sanitization, database, or contracts. | ADR-015, ADR-016 | WO-008 | `WO_008_VALIDATION.md`; unchanged code/schema checksums | GATE-WO-008 |


## WO-009 Provider SDK Foundation Traceability

| Requirement | ADR | Work Order | Tests / Validation | Gate |
|---|---|---|---|---|
| Shared provider SDK must conform to the provider interface contract. | ADR-015, ADR-017 | WO-009 | `tests/providers/test_provider_sdk.py`; `WO_009_VALIDATION.md` | GATE-WO-009 |
| Provider capabilities must be generic and provider-independent. | ADR-016, ADR-017 | WO-009 | Capability model tests in `tests/providers/test_provider_sdk.py` | GATE-WO-009 |
| Provider exceptions must normalize contract-defined failures. | ADR-013, ADR-016, ADR-017 | WO-009 | Exception hierarchy tests in `tests/providers/test_provider_sdk.py` | GATE-WO-009 |
| Provider health must support healthy, degraded, and unavailable states. | ADR-015, ADR-017 | WO-009 | Health model tests in `tests/providers/test_provider_sdk.py` | GATE-WO-009 |
| Symbol and timeframe resolution must remain reusable without provider mappings. | ADR-015, ADR-016, ADR-017 | WO-009 | Symbol/timeframe resolution tests in `tests/providers/test_provider_sdk.py` | GATE-WO-009 |
| WO-009 must not implement concrete providers, downloaders, parsers, database loaders, or trading logic. | Governance v2.0, ADR-017 | WO-009 | Scope validation in `WO_009_VALIDATION.md`; provider SDK forbidden integration tests | GATE-WO-009 |

## WO-010 Traceability — Dukascopy Adapter Skeleton

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| First concrete provider skeleton must inherit from shared SDK foundation | ADR-017, ADR-018 | WO-010 | `tests/providers/test_dukascopy_adapter.py` | GATE-WO-010 |
| Dukascopy adapter must resolve the provider interface without downloader implementation | ADR-015, ADR-018 | WO-010 | `tests/providers/test_dukascopy_adapter.py` | GATE-WO-010 |
| Dukascopy capabilities must be static declarations only | ADR-016, ADR-018 | WO-010 | `tests/providers/test_dukascopy_adapter.py` | GATE-WO-010 |
| Symbol and timeframe mapping must be infrastructure-only with representative examples | ADR-015, ADR-018 | WO-010 | `tests/providers/test_dukascopy_adapter.py` | GATE-WO-010 |
| No provider communication, downloader, parser, database loader, or trading logic may be introduced | ADR-015, ADR-017, ADR-018 | WO-010 | `tests/providers/test_dukascopy_adapter.py` | GATE-WO-010 |


## WO-011 Traceability

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| REQ-WO-011-MT5-SKELETON: MT5 must have a concrete provider skeleton inheriting from the shared SDK without terminal communication. | ADR-019 | WO-011 | `tests/providers/test_mt5_adapter.py` | GATE-WO-011 |
| REQ-WO-011-NO-TERMINAL-COMMUNICATION: The skeleton must not import MetaTrader5 or call terminal APIs. | ADR-019 | WO-011 | `tests/providers/test_mt5_adapter.py` | GATE-WO-011 |
| REQ-WO-011-MAPPINGS: MT5 symbol and timeframe mapping infrastructure must be representative only and static. | ADR-019 | WO-011 | `tests/providers/test_mt5_adapter.py` | GATE-WO-011 |


## WO-012 Traceability

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| REQ-WO-012-YAHOO-SKELETON: Yahoo Finance must have a concrete provider skeleton inheriting from the shared SDK without external communication. | ADR-020 | WO-012 | `tests/providers/test_yahoo_adapter.py` | GATE-WO-012 |
| REQ-WO-012-NO-YAHOO-CLIENTS: The skeleton must not import third-party Yahoo finance clients or perform HTTP requests. | ADR-020 | WO-012 | `tests/providers/test_yahoo_adapter.py` | GATE-WO-012 |
| REQ-WO-012-MAPPINGS: Yahoo Finance symbol and timeframe mapping infrastructure must be representative only and static. | ADR-020 | WO-012 | `tests/providers/test_yahoo_adapter.py` | GATE-WO-012 |
| REQ-WO-012-CONTRACT-CONFORMANCE: Yahoo Finance skeleton must conform to provider interface, capability, and SDK contracts. | ADR-015, ADR-016, ADR-017, ADR-020 | WO-012 | `tests/providers/test_yahoo_adapter.py`; `WO_012_VALIDATION.md` | GATE-WO-012 |


## BP-002 Baseline Traceability

| Requirement | ADR / Governance | Work Order / Baseline | Tests / Validation | Gate |
|---|---|---|---|---|
| Provider Layer baseline must freeze approved WO-009 through WO-012 state without modifying protected implementation areas. | Governance v2.0, ADR-015, ADR-016, ADR-017, ADR-018, ADR-019, ADR-020 | BP-002 | Protected directory checksum validation; `113 passed` | GATE-BP-002 |
| Gate history must reflect WO-006 through WO-012 as PASS WITH MINOR CHANGES. | Governance v2.0 | BP-002 | Governance document review | GATE-BP-002 |
| README must show only the current project test baseline without obsolete validation ambiguity. | Governance v2.0 | BP-002 | README review; `113 passed` | GATE-BP-002 |

## WO-013 Traceability

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Provider-independent historical download job lifecycle | ADR-021 | WO-013 | `tests/download/test_job_manager.py` | GATE-WO-013 / GATE-CO-013 PASS |
| Immutable job descriptors with UTC timestamps | ADR-021 | WO-013 | `tests/download/test_job_manager.py` | GATE-WO-013 / GATE-CO-013 PASS |
| Legal state transition validation | ADR-021 | WO-013 | `tests/download/test_job_manager.py` | GATE-WO-013 / GATE-CO-013 PASS |
| In-memory queue without scheduling, workers, or provider interaction | ADR-021 | WO-013 | `tests/download/test_job_manager.py` | GATE-WO-013 / GATE-CO-013 PASS |
| Lifecycle event records without event bus implementation | ADR-021 | WO-013 | `tests/download/test_job_manager.py` | GATE-WO-013 / GATE-CO-013 PASS |


## CO-013 Traceability

| Requirement | ADR | Work Order / Correction | Tests | Gate |
|---|---|---|---|---|
| Cancelled queued jobs must never be started from stale queue snapshots. | ADR-021 | CO-013 | `tests/download/test_job_manager.py` | GATE-CO-013 PASS |
| `dequeue()` must consult the canonical job state in `_jobs` and skip stale entries. | ADR-021 | CO-013 | `tests/download/test_job_manager.py` | GATE-CO-013 PASS |
| A job with `JobCancelled` must not later emit `JobStarted` for the same job due to stale dequeue behavior. | ADR-021 | CO-013 | `tests/download/test_job_manager.py` | GATE-CO-013 PASS |


## WO-014 Traceability

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Historical Download Orchestrator must assign queued jobs to providers without executing downloads. | ADR-022 | WO-014 | `tests/download/test_download_orchestrator.py` | GATE-WO-014 PASS WITH MINOR CHANGES |
| Provider selection must use static capability declarations and priority policy. | ADR-016, ADR-022 | WO-014 | `tests/download/test_download_orchestrator.py` | GATE-WO-014 PASS WITH MINOR CHANGES |
| Unsupported providers must be rejected with auditable orchestration events. | ADR-022 | WO-014 | `tests/download/test_download_orchestrator.py` | GATE-WO-014 PASS WITH MINOR CHANGES |
| Logical reservation must not implement workers, locks, distributed scheduling, or persistence. | ADR-022 | WO-014 | `tests/download/test_download_orchestrator.py`; `WO_014_VALIDATION.md` | GATE-WO-014 PASS WITH MINOR CHANGES |
| Orchestration layer must not add provider communication, parsing, database loading, threading, multiprocessing, or trading logic. | Governance v2.0, ADR-022 | WO-014 | `tests/download/test_download_orchestrator.py`; `WO_014_VALIDATION.md` | GATE-WO-014 PASS WITH MINOR CHANGES |

## WO-015 Traceability - Historical Download Execution Contract

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Provider-neutral execution request/result contracts | ADR-023 | WO-015 | `tests/download/test_download_execution_contract.py` | GATE-WO-015 PASS WITH MINOR CHANGES |
| UTC and date-range validation for execution boundary | ADR-023 | WO-015 | `tests/download/test_download_execution_contract.py` | GATE-WO-015 PASS WITH MINOR CHANGES |
| Artifact metadata without filesystem side effects | ADR-023 | WO-015 | `tests/download/test_download_execution_contract.py` | GATE-WO-015 PASS WITH MINOR CHANGES |
| Provider-neutral error representation | ADR-023 | WO-015 | `tests/download/test_download_execution_contract.py` | GATE-WO-015 PASS WITH MINOR CHANGES |



## WO-016 Traceability - Raw Archive & Artifact Manifest Manager

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Metadata-only archive manifests must describe future raw artifacts without creating files. | ADR-024 | WO-016 | `tests/download/test_archive_manifest.py` | GATE-WO-016 PASS WITH MINOR CHANGES |
| Logical archive layout must be provider-independent and abstract rather than OS-specific. | ADR-024 | WO-016 | `tests/download/test_archive_manifest.py` | GATE-WO-016 PASS WITH MINOR CHANGES |
| Checksum contract must validate SHA-256 and legacy MD5 syntax without calculating hashes. | ADR-024 | WO-016 | `tests/download/test_archive_manifest.py` | GATE-WO-016 PASS WITH MINOR CHANGES |
| Artifact validation must verify manifest completeness, checksum syntax, logical path syntax, and contract version without file existence checks. | ADR-024 | WO-016 | `tests/download/test_archive_manifest.py`; `WO_016_VALIDATION.md` | GATE-WO-016 PASS WITH MINOR CHANGES |
| WO-016 must not add downloads, provider communication, filesystem writes, parsing, PostgreSQL, concurrency, or trading logic. | Governance v2.0, ADR-024 | WO-016 | `tests/download/test_archive_manifest.py`; `WO_016_VALIDATION.md` | GATE-WO-016 PASS WITH MINOR CHANGES |


## BP-003 Baseline Traceability

| Requirement | ADR / Governance | Work Order / Baseline | Tests / Validation | Gate |
|---|---|---|---|---|
| Download Foundation baseline must freeze approved WO-013/CO-013 through WO-016 state without modifying protected implementation areas. | Governance v2.0, ADR-021, ADR-022, ADR-023, ADR-024 | BP-003 | Protected component checksum validation; `159 passed` | GATE-BP-003 |
| Gate history must reflect WO-013/CO-013, WO-014, WO-015, and WO-016 final approved statuses. | Governance v2.0 | BP-003 | Governance document review | GATE-BP-003 |
| README must identify BP-003 and the current project test baseline without pending-review ambiguity. | Governance v2.0 | BP-003 | README review; `159 passed` | GATE-BP-003 |

## WO-017 Traceability - Historical Download Worker Skeleton

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Worker accepts execution requests without provider execution | ADR-025 | WO-017 | `tests/download/test_download_worker.py` | GATE-WO-017 PASS WITH MINOR CHANGES |
| Worker lifecycle validates legal transitions and terminal states | ADR-025 | WO-017 | `tests/download/test_download_worker.py` | GATE-WO-017 PASS WITH MINOR CHANGES |
| Worker events are immutable records without event bus implementation | ADR-025 | WO-017 | `tests/download/test_download_worker.py` | GATE-WO-017 PASS WITH MINOR CHANGES |
| Worker implementation avoids IO, provider communication, parsing, persistence, concurrency, and trading logic | ADR-025 | WO-017 | `tests/download/test_download_worker.py` | GATE-WO-017 PASS WITH MINOR CHANGES |


## BP-004 Baseline Traceability

| Requirement | ADR / Governance | Work Order / Baseline | Tests / Validation | Gate |
|---|---|---|---|---|
| Execution Foundation baseline must freeze approved BP-003 plus WO-017 state without modifying protected Provider SDK, provider skeletons, SQLAlchemy models, Alembic migrations, configs, approved contracts, or download-foundation components. | Governance v2.0, ADR-021, ADR-022, ADR-023, ADR-024, ADR-025 | BP-004 | Protected component checksum validation; `170 passed` | GATE-BP-004 |
| Gate history must reflect WO-017 as PASS WITH MINOR CHANGES and BP-004 as BASELINE CREATED. | Governance v2.0 | BP-004 | Governance document review | GATE-BP-004 |
| README must identify BP-004 and the current project test baseline without obsolete BP-003/WO-017 exclusion ambiguity. | Governance v2.0 | BP-004 | README review; `170 passed` | GATE-BP-004 |
| Documentation cleanup must clarify Worker result `started_at` semantics and keep `WorkerPreparing` as a future consideration only. | Governance v2.0, ADR-025 | BP-004 | Phase 16 documentation review | GATE-BP-004 |


## WO-018 Provider Execution Bridge Traceability

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Provider-neutral bridge from execution request to BaseProvider | ADR-026 | WO-018 | `tests/download/test_execution_bridge.py` | GATE-WO-018 PASS WITH MINOR CHANGES |
| NotImplementedError maps to failed execution result | ADR-026 | WO-018 | `tests/download/test_execution_bridge.py` | GATE-WO-018 PASS WITH MINOR CHANGES |
| Provider SDK exceptions map to provider-neutral execution errors | ADR-026 | WO-018 | `tests/download/test_execution_bridge.py` | GATE-WO-018 PASS WITH MINOR CHANGES |
| No HTTP, provider runtime, parsing, persistence, threading, multiprocessing, or trading logic | ADR-026 | WO-018 | `tests/download/test_execution_bridge.py` | GATE-WO-018 PASS WITH MINOR CHANGES |


## BP-005 Baseline Traceability

| Requirement | ADR / Governance | Work Order / Baseline | Tests / Validation | Gate |
|---|---|---|---|---|
| Execution Bridge baseline must freeze approved BP-004 plus WO-018 state without modifying protected Provider SDK, provider skeletons, SQLAlchemy models, Alembic migrations, configs, approved contracts, download foundation components, worker skeleton, or execution bridge code. | Governance v2.0, ADR-026 | BP-005 | Protected component checksum validation; `178 passed` | GATE-BP-005 |
| Gate history must reflect WO-018 as PASS WITH MINOR CHANGES and BP-005 as BASELINE CREATED. | Governance v2.0 | BP-005 | Governance document review | GATE-BP-005 |
| README must identify BP-005 and the current project test baseline. | Governance v2.0 | BP-005 | README review; `178 passed` | GATE-BP-005 |
| AO-018 non-blocking items must be carried forward as technical debt without implementation changes. | Governance v2.0, ADR-026 | BP-005 | `TECHNICAL_DEBT.md`; documentation review | GATE-BP-005 |

## WO-019 – Provider Contract Conformance Test Suite

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Validate BaseProvider implementations without provider runtime communication | ADR-027 | WO-019 | `tests/providers/test_provider_conformance.py` | GATE-WO-019 PASS WITH MINOR CHANGES |
| Validate provider capabilities, metadata, health, symbol resolution, and timeframe resolution | ADR-027 | WO-019 | `tests/providers/test_provider_conformance.py` | GATE-WO-019 PASS WITH MINOR CHANGES |
| Preserve provider-independent behavior and avoid provider-specific branching | ADR-027 | WO-019 | `tests/providers/test_provider_conformance.py` | GATE-WO-019 PASS WITH MINOR CHANGES |

## BP-006 Baseline Traceability

| Requirement | ADR / Governance | Work Order / Baseline | Tests / Validation | Gate |
|---|---|---|---|---|
| Provider Conformance Suite baseline must freeze approved BP-005 plus WO-019 state without modifying protected Provider SDK, provider skeletons, provider conformance code, SQLAlchemy models, Alembic migrations, configs, approved contracts, download foundation components, worker skeleton, or execution bridge code. | Governance v2.0, ADR-027 | BP-006 | Protected component checksum validation; `189 passed` | GATE-BP-006 |
| Gate history must reflect WO-019 as PASS WITH MINOR CHANGES and BP-006 as BASELINE CREATED. | Governance v2.0 | BP-006 | Governance document review | GATE-BP-006 |
| README must identify BP-006 and the current project test baseline. | Governance v2.0 | BP-006 | README review; `189 passed` | GATE-BP-006 |
| AO-019 non-blocking items must be carried forward as technical debt without implementation changes. | Governance v2.0, ADR-027 | BP-006 | `TECHNICAL_DEBT.md`; documentation review | GATE-BP-006 |

## WO-020 – Dukascopy Minimal Historical Download

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Implement controlled Dukascopy minimal historical request path without production downloader behavior | ADR-028 | WO-020 | `tests/providers/test_dukascopy_minimal_download.py` | GATE-WO-020 PASS WITH MINOR CHANGES |
| Use injected transport and mocked tests only | ADR-028 | WO-020 | `tests/providers/test_dukascopy_minimal_download.py` | GATE-WO-020 PASS WITH MINOR CHANGES |
| Return provider artifact metadata only with no parsing, archive writing, or database loading | ADR-028 | WO-020 | `tests/providers/test_dukascopy_minimal_download.py` | GATE-WO-020 PASS WITH MINOR CHANGES |


## BP-007 Baseline Traceability

| Requirement | ADR / Governance | Work Order / Baseline | Tests / Validation | Gate |
|---|---|---|---|---|
| Dukascopy Minimal Adapter baseline must freeze approved BP-006 plus WO-020 state without modifying protected Provider SDK, provider skeletons, provider conformance suite, execution bridge, SQLAlchemy models, Alembic migrations, configs, approved contracts, or Dukascopy minimal adapter code. | Governance v2.0, ADR-028 | BP-007 | Protected component checksum validation; `198 passed` | GATE-BP-007 |
| Gate history must reflect WO-020 as PASS WITH MINOR CHANGES and BP-007 as BASELINE CREATED. | Governance v2.0 | BP-007 | Governance document review | GATE-BP-007 |
| README must identify BP-007 and the current project test baseline. | Governance v2.0 | BP-007 | README review; `198 passed` | GATE-BP-007 |
| AO-020 non-blocking documentation items must be carried forward as technical debt without functional changes. | Governance v2.0, ADR-028 | BP-007 | `TECHNICAL_DEBT.md`; documentation review | GATE-BP-007 |


## WO-021 – Dukascopy Response Parser Contract

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Validate structured raw Dukascopy response payloads without provider communication | ADR-029 | WO-021 | `tests/providers/test_dukascopy_parser.py` | GATE-WO-021 PASS WITH MINOR CHANGES |
| Normalize valid payloads into immutable parser models | ADR-029 | WO-021 | `tests/providers/test_dukascopy_parser.py` | GATE-WO-021 PASS WITH MINOR CHANGES |
| Map parser failures into the Provider SDK `DataFormatError` hierarchy | ADR-029 | WO-021 | `tests/providers/test_dukascopy_parser.py` | GATE-WO-021 PASS WITH MINOR CHANGES |
| Prevent parser scope creep into IO, archive writing, database loading, provider communication, or trading logic | ADR-029 | WO-021 | `tests/providers/test_dukascopy_parser.py`; `WO_021_VALIDATION.md` | GATE-WO-021 PASS WITH MINOR CHANGES |


## BP-008 Baseline Traceability

| Requirement | ADR / Governance | Work Order / Baseline | Tests / Validation | Gate |
|---|---|---|---|---|
| Dukascopy Parser baseline must freeze approved BP-007 plus WO-021 state without modifying protected Provider SDK, provider skeleton behavior, provider conformance suite, Dukascopy minimal adapter behavior, Dukascopy parser behavior, Execution Bridge, SQLAlchemy models, Alembic migrations, configs, or approved contracts. | Governance v2.0, ADR-029 | BP-008 | Protected component checksum validation; `212 passed` | GATE-BP-008 |
| Gate history must reflect WO-021 as PASS WITH MINOR CHANGES and BP-008 as BASELINE CREATED. | Governance v2.0 | BP-008 | Governance document review | GATE-BP-008 |
| README must identify BP-008 and the current project test baseline. | Governance v2.0 | BP-008 | README review; `212 passed` | GATE-BP-008 |
| AO-021 non-blocking documentation items must be carried forward as technical debt without functional changes. | Governance v2.0, ADR-029 | BP-008 | `TECHNICAL_DEBT.md`; documentation review | GATE-BP-008 |


## WO-022 Traceability

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Archive write planning must remain metadata-only with no filesystem IO | ADR-030 | WO-022 | `tests/download/test_archive_write_planner.py`; `WO_022_VALIDATION.md` | GATE-WO-022 PASS WITH MINOR CHANGES |
| Archive write plans must validate manifest and parser metadata compatibility | ADR-030 | WO-022 | `tests/download/test_archive_write_planner.py` | GATE-WO-022 PASS WITH MINOR CHANGES |
| Archive write plans and events must be immutable | ADR-030 | WO-022 | `tests/download/test_archive_write_planner.py` | GATE-WO-022 PASS WITH MINOR CHANGES |


## BP-009 Baseline Traceability

| Requirement | ADR / Governance | Work Order / Baseline | Tests / Validation | Gate |
|---|---|---|---|---|
| Archive Planning Layer baseline must freeze approved BP-008 plus WO-022 state without modifying protected Provider SDK, provider skeletons, provider conformance suite, Dukascopy adapter, Dukascopy parser, archive planning layer, Execution Bridge, SQLAlchemy models, Alembic migrations, configs, or approved contracts. | Governance v2.0, ADR-030 | BP-009 | Protected component checksum validation; `221 passed` | GATE-BP-009 |
| Gate history must reflect WO-022 as PASS WITH MINOR CHANGES and BP-009 as BASELINE CREATED. | Governance v2.0 | BP-009 | Governance document review | GATE-BP-009 |
| README must identify BP-009 and the current project test baseline. | Governance v2.0 | BP-009 | README review; `221 passed` | GATE-BP-009 |
| AO-022 non-blocking documentation items must be carried forward as technical debt without functional changes. | Governance v2.0, ADR-030 | BP-009 | `TECHNICAL_DEBT.md`; documentation review | GATE-BP-009 |


## WO-023 – Raw Archive Writer Minimal Implementation

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Execute approved archive write plans through storage abstraction | ADR-031 | WO-023 | `tests/download/test_archive_writer.py` | GATE-WO-023 |
| Enforce logical path validation and conservative overwrite behavior | ADR-031 | WO-023 | `tests/download/test_archive_writer.py` | GATE-WO-023 |
| Preserve exclusions for checksum calculation, compression, PostgreSQL loading, bulk pipeline, concurrency, and trading logic | ADR-031 | WO-023 | `tests/download/test_archive_writer.py` | GATE-WO-023 |


## BP-010 Baseline Traceability

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Raw Archive Writer baseline must freeze approved BP-009 plus WO-023 state without modifying protected Provider SDK, provider skeletons, provider conformance suite, Dukascopy adapter, Dukascopy parser, archive planning layer, raw archive writer code, Execution Bridge, SQLAlchemy models, Alembic migrations, configs, or approved contracts. | Governance v2.0, ADR-031 | BP-010 | Protected component checksum validation; `232 passed` | GATE-BP-010 |
| Gate history must reflect WO-023 as PASS WITH MINOR CHANGES and BP-010 as BASELINE CREATED. | Governance v2.0 | BP-010 | Governance document review | GATE-BP-010 |
| README must identify BP-010 and the current project test baseline. | Governance v2.0 | BP-010 | README review; `232 passed` | GATE-BP-010 |
| AO-023 non-blocking documentation items must be carried forward as technical debt without functional changes. | Governance v2.0, ADR-031 | BP-010 | `TECHNICAL_DEBT.md`; documentation review | GATE-BP-010 |


## REQ-WO-024-ARCHIVE-INTEGRITY

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Verify archived artifact integrity using provider-independent metadata. | ADR-032 | WO-024 | `tests/download/test_archive_integrity.py` | GATE-WO-024 PASS WITH MINOR CHANGES |
| Validate SHA-256 checksum, file size, missing artifact state, and logical artifact identity. | ADR-032 | WO-024 | `tests/download/test_archive_integrity.py` | GATE-WO-024 PASS WITH MINOR CHANGES |
| Exclude PostgreSQL loading, bulk pipeline, compression, lifecycle management, provider communication, and trading logic. | ADR-032 | WO-024 | forbidden-scope tests and WO-024 validation | GATE-WO-024 PASS WITH MINOR CHANGES |


## BP-011 Baseline Traceability

| Requirement | ADR / Governance | Work Order / Baseline | Tests / Validation | Gate |
|---|---|---|---|---|
| Archive Integrity Verification baseline must freeze approved BP-010 plus WO-024 state without modifying protected Provider SDK, provider skeletons, provider conformance suite, Dukascopy adapter, Dukascopy parser, archive planning, archive writer, archive integrity verifier, SQLAlchemy models, Alembic migrations, configs, or approved contracts. | Governance v2.0, ADR-032 | BP-011 | Protected component checksum validation; `239 passed` | GATE-BP-011 |
| Gate history must reflect WO-024 as PASS WITH MINOR CHANGES and BP-011 as BASELINE CREATED. | Governance v2.0 | BP-011 | Governance document review | GATE-BP-011 |
| README must identify BP-011 and the current project test baseline. | Governance v2.0 | BP-011 | README review; `239 passed` | GATE-BP-011 |
| AO-024 non-blocking documentation items must be carried forward as technical debt without functional changes. | Governance v2.0, ADR-032 | BP-011 | `TECHNICAL_DEBT.md`; documentation review | GATE-BP-011 |

## WO-025 Database Loader Foundation Traceability

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Define immutable database load contracts | ADR-033 | WO-025 | `tests/database/test_loader_foundation.py` | GATE-WO-025 |
| Define immutable load plans and validation requirements | ADR-033 | WO-025 | `tests/database/test_loader_foundation.py` | GATE-WO-025 |
| Define abstract loader preparation boundary without database execution | ADR-033 | WO-025 | `tests/database/test_loader_foundation.py` | GATE-WO-025 |
| Prevent SQL execution, PostgreSQL connections, filesystem IO, provider communication, concurrency, and trading logic | ADR-033 | WO-025 | `tests/database/test_loader_foundation.py` | GATE-WO-025 |

## BP-012 Baseline Traceability

| Requirement | ADR / Governance | Work Order / Baseline | Tests / Validation | Gate |
|---|---|---|---|---|
| Database Loader Foundation baseline must freeze approved BP-011 plus WO-025 state without modifying Provider SDK, provider skeletons, Dukascopy adapter, Dukascopy parser, archive integrity verifier, database loader foundation code, SQLAlchemy models, Alembic migrations, configs, or approved contracts. | Governance v2.0, ADR-033 | BP-012 | Protected component checksum validation; `251 passed` | GATE-BP-012 |
| Gate history must reflect WO-025 as PASS WITH MINOR CHANGES and BP-012 as BASELINE CREATED. | Governance v2.0 | BP-012 | Governance document review | GATE-BP-012 |
| README must identify BP-012 and the current project test baseline. | Governance v2.0 | BP-012 | README review; `251 passed` | GATE-BP-012 |
| AO-025 non-blocking documentation items must be carried forward as technical debt without functional changes. | Governance v2.0, ADR-033 | BP-012 | `TECHNICAL_DEBT.md`; documentation review | GATE-BP-012 |

| Database sessions must have a metadata-only lifecycle boundary before database execution is introduced. | ADR-034 | WO-026 | `tests/database/test_database_session.py` | GATE-WO-026 |
| WO-026 must not execute SQL, COPY, UPSERT, transactions, filesystem IO, provider communication, concurrency, or trading logic. | ADR-034, Governance v2.0 | WO-026 | Forbidden-scope source checks; `259 passed` | GATE-WO-026 |


## BP-013 Baseline Traceability

| Requirement | ADR / Governance | Work Order / Baseline | Tests / Validation | Gate |
|---|---|---|---|---|
| BP-013 must freeze the approved Database Session Boundary without modifying protected implementation components. | Governance v2.0, ADR-033, ADR-034 | BP-013 | Protected component checksum validation; `259 passed` | GATE-BP-013 |
| Gate history must reflect WO-026 as PASS WITH MINOR CHANGES and BP-013 as the current baseline. | Governance v2.0 | BP-013 | Governance document review | GATE-BP-013 |
| README and baseline documentation must show the current project test baseline without pending-review ambiguity. | Governance v2.0 | BP-013 | README review; `259 passed` | GATE-BP-013 |
| AO-026 carried-forward items must be recorded as documentation-only technical debt. | Governance v2.0 | BP-013 | `TECHNICAL_DEBT.md` review | GATE-BP-013 |

| PostgreSQL connection lifecycle must be isolated behind the Database Session Boundary with sanitized metadata and no data loading. | ADR-035 | WO-027 | `tests/database/test_postgres_connection_adapter.py` | GATE-WO-027 pending review |


## REQ-BP-014-POSTGRES-BASELINE

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Freeze the approved PostgreSQL Connection Adapter baseline without adding SQL execution, data loading, transactions, pooling policy, ORM persistence, or trading logic. | ADR-035 | WO-027 / BP-014 | `tests/database/test_postgres_connection_adapter.py`; full suite collected `275` tests | GATE-WO-027 / GATE-BP-014 |

## WO-028 Database Load Executor Skeleton Traceability

| Requirement | ADR | Work Order | Tests | Gate |
|---|---|---|---|---|
| Coordinate validated LoadPlan with loader/session/adapter lifecycle without SQL execution. | ADR-036 | WO-028 | `tests/database/test_load_executor.py` | GATE-WO-028 pending review |
| Produce immutable execution results and metadata-only events. | ADR-036 | WO-028 | `tests/database/test_load_executor.py` | GATE-WO-028 pending review |
| Reject unapproved LoadPlan objects before opening execution boundaries. | ADR-036 | WO-028 | `tests/database/test_load_executor.py` | GATE-WO-028 pending review |
| Close open session and connection boundaries after preparation or failure. | ADR-036 | WO-028 | `tests/database/test_load_executor.py` | GATE-WO-028 pending review |
| Prevent SQL execution, COPY/UPSERT, transactions, ORM persistence, filesystem IO, provider communication, concurrency, and trading logic. | ADR-036, Governance v2.0 | WO-028 | Forbidden-scope checks | GATE-WO-028 pending review |
