# trading_system

Official architecture-first trading system project baseline.

## Baseline

**Package:** `trading_system_baseline_v1_0_BP_014.zip`  
**Current package:** `BP-014 official baseline`  
**Baseline date:** 2026-06-29  
**Current state:** BP-014 freezes the PostgreSQL Connection Adapter after WO-027 approval  
**Governance status:** Governance v2.0  
**Current test status:** `275 collected`; WO-027 direct tests passed

## Approved Gate Status

| Phase / Order | Status |
|---|---|
| Phase 1 / WO-001 | PASS |
| Phase 2A / WO-002 | PASS WITH MINOR CHANGES |
| Phase 2B / WO-003 | PASS WITH MINOR CHANGES |
| Phase 3 / WO-004 | PASS WITH MINOR CHANGES |
| CO-004 | PASS WITH MINOR CHANGES |
| Phase 4 / WO-005 | FAIL |
| CO-005 | PASS |
| GF-001 | PASS |
| WO-006 | PASS WITH MINOR CHANGES |
| WO-007 | PASS WITH MINOR CHANGES |
| WO-008 | PASS WITH MINOR CHANGES |
| WO-009 | PASS WITH MINOR CHANGES |
| WO-010 | PASS WITH MINOR CHANGES |
| WO-011 | PASS WITH MINOR CHANGES |
| WO-012 | PASS WITH MINOR CHANGES |
| BP-002 | BASELINE CREATED |
| WO-013 | FAIL |
| CO-013 | PASS |
| WO-014 | PASS WITH MINOR CHANGES |
| WO-015 | PASS WITH MINOR CHANGES |
| WO-016 | PASS WITH MINOR CHANGES |
| BP-003 | BASELINE CREATED |
| WO-017 | PASS WITH MINOR CHANGES |
| BP-004 | BASELINE CREATED |
| WO-018 | PASS WITH MINOR CHANGES |
| BP-005 | BASELINE CREATED |
| WO-019 | PASS WITH MINOR CHANGES |
| BP-006 | BASELINE CREATED |
| WO-020 | PASS WITH MINOR CHANGES |
| BP-007 | BASELINE CREATED |
| WO-021 | PASS WITH MINOR CHANGES |
| BP-008 | BASELINE CREATED |
| WO-022 | PASS WITH MINOR CHANGES |
| BP-009 | BASELINE CREATED |
| WO-023 | PASS WITH MINOR CHANGES |
| BP-010 | BASELINE CREATED |
| WO-024 | PASS WITH MINOR CHANGES |
| BP-011 | BASELINE CREATED |
| WO-025 | PASS WITH MINOR CHANGES |
| BP-012 | BASELINE CREATED |
| WO-026 | PASS WITH MINOR CHANGES |
| BP-013 | BASELINE CREATED |
| WO-027 | PASS WITH MINOR CHANGES |
| BP-014 | BASELINE CREATED |

## Included Scope

- Asset and data-source architecture.
- Official asset universe configuration.
- Database architecture documentation.
- SQLAlchemy 2.x declarative schema models.
- Alembic initial migration using explicit operations.
- Metadata-only validation tests.
- Governance v2.0 documentation and ADRs.
- Phase 5 historical data pipeline architecture documentation.
- Phase 6 canonical market data contract.
- Phase 7 provider interface contracts.
- Phase 8 shared Provider SDK Foundation abstractions.
- Phase 9 Dukascopy adapter skeleton.
- Phase 10 MetaTrader 5 adapter skeleton.
- Phase 11 Yahoo Finance adapter skeleton.
- BP-002 Provider Layer baseline manifest.
- Phase 12 provider-independent Historical Download Job Manager.
- CO-013 lifecycle correction preventing cancelled queued jobs from starting.
- Phase 13 Historical Download Orchestrator for provider selection and logical reservation.
- Phase 14 Historical Download Execution Contract for provider-neutral request/result/artifact/error records.
- Phase 15 Raw Archive & Artifact Manifest Manager for metadata-only archive descriptions.
- BP-003 Download Foundation baseline manifest.
- Phase 16 Historical Download Worker Skeleton for lifecycle-only processing of `DownloadExecutionRequest` objects.
- BP-004 Execution Foundation baseline manifest.
- Phase 17 Provider Execution Bridge between `DownloadExecutionRequest` and `BaseProvider`.
- BP-005 Execution Bridge baseline manifest.
- Phase 18 Provider Contract Conformance Test Suite using fake providers only.
- BP-006 Provider Conformance Suite baseline manifest.
- Phase 19 Dukascopy minimal historical download capability with injected mocked transport tests.
- BP-007 Dukascopy Minimal Adapter baseline manifest.
- Phase 20 Dukascopy Response Parser Contract for structural payload validation and immutable parser models.
- Phase 21 Raw Archive Write Planning Layer for immutable metadata-only archive write plans.
- BP-009 Archive Planning Layer baseline manifest.
- Phase 22 Raw Archive Writer Minimal Implementation for executing approved archive write plans through a storage abstraction.
- BP-010 Raw Archive Writer baseline manifest.
- Phase 23 Archive Integrity Verification for already-written artifacts.
- BP-011 Archive Integrity Verification baseline manifest.
- Phase 24 Database Loader Foundation for immutable load contracts, load plans, loader events, and non-executing load preparation.
- BP-012 Database Loader Foundation baseline manifest.
- Phase 25 Database Session Boundary.
- BP-013 Database Session Boundary baseline manifest.
- Phase 26 PostgreSQL Connection Adapter for connection lifecycle behind the Database Session Boundary.
- BP-014 PostgreSQL Connection Adapter baseline manifest.

## Explicitly Not Included

- Data ingestion.
- Broad provider API integrations beyond the WO-020 minimal injected Dukascopy request path.
- Real network calls in tests.
- Provider API calls for MT5/Yahoo or production Dukascopy workflows.
- Real MT5, Dukascopy, or Yahoo Finance integrations.
- CSV import, COPY, UPSERT, or Parquet parsing workflows.
- Runtime PostgreSQL connection.
- Feature computation.
- Signal generation.
- Trading logic.
- Historical downloader implementation.
- Provider network communication beyond the injected minimal Dukascopy transport boundary; downloader, parser, authentication, storage, or runtime metadata fetch.
- Production archive lifecycle, checksum calculation, compression, retention, archive cleanup, or object storage.
- Filesystem archive writes outside the approved WO-023 minimal storage abstraction and temporary-directory tests.
- Worker pools, thread pools, process pools, retry schedulers, or distributed execution.
- Real provider conformance against production adapters.
- Complete production parser, CSV parsing, binary parsing, tick parsing, compression, archive lifecycle management, PostgreSQL loading execution, COPY, UPSERT, INSERT, UPDATE, DELETE, transactions, connection pools, ORM persistence, bulk download, retry engine, threading, multiprocessing, trading logic, WO-028, or any later phase work.

## Main Directories

```text
trading_system/
├── alembic/
├── configs/
├── docs/
│   ├── adr/
│   ├── contracts/
│   ├── governance/
│   ├── phase_1/
│   ├── phase_2a/
│   ├── phase_2b/
│   ├── phase_3/
│   ├── phase_4/
│   ├── phase_5/
│   ├── phase_8/
│   ├── phase_9/
│   ├── phase_10/
│   ├── phase_11/
│   ├── phase_12/
│   ├── phase_13/
│   ├── phase_14/
│   ├── phase_15/
│   ├── phase_16/
│   ├── phase_17/
│   ├── phase_18/
│   ├── phase_19/
│   ├── phase_20/
│   ├── phase_21/
│   ├── phase_22/
│   ├── phase_23/
│   ├── phase_24/
│   ├── phase_25/
│   └── specifications/
├── src/trading_system/
├── tests/
├── README.md
├── pyproject.toml
├── alembic.ini
├── .gitignore
└── .env.example
```

## Governance Documents

- `docs/governance/ENGINEERING_SPECIFICATION.md`
- `docs/governance/PROJECT_BASELINE.md`
- `docs/governance/GATE_HISTORY.md`
- `docs/governance/TECHNICAL_DEBT.md`
- `docs/governance/CHANGE_LOG.md`
- `docs/governance/REQUIREMENTS_TRACEABILITY.md`
- `docs/governance/GOVERNANCE_VERSION.md`
- `docs/governance/BASELINE_BP_002.md`
- `docs/governance/BASELINE_BP_003.md`
- `docs/governance/BASELINE_BP_004.md`
- `docs/governance/BASELINE_BP_005.md`
- `docs/governance/BASELINE_BP_006.md`
- `docs/governance/BASELINE_BP_007.md`
- `docs/governance/BASELINE_BP_008.md`
- `docs/governance/BASELINE_BP_009.md`
- `docs/governance/BASELINE_BP_010.md`
- `docs/governance/BASELINE_BP_011.md`

## Validation

Run:

```bash
pytest -q
```

Expected current BP-011 baseline result:

```text
239 passed
```

## BP-004 Execution Foundation

BP-004 freezes the approved execution foundation after BP-003 and WO-017. WO-017 is included in this baseline as a lifecycle-only worker skeleton. The worker accepts `DownloadExecutionRequest` objects, manages immutable execution contexts and worker events, and produces provider-neutral execution results without performing downloads, provider communication, filesystem IO, parsing, PostgreSQL loading, threading, multiprocessing, or trading logic.


## BP-005 Execution Bridge Baseline

BP-005 freezes the approved Provider Execution Bridge after BP-004 and WO-018. The bridge invokes `BaseProvider` contract methods abstractly and maps provider outcomes into `DownloadExecutionResult` objects. It does not include real downloads, provider communication, HTTP, filesystem IO, archive writing, parsing, PostgreSQL loading, threading, multiprocessing, or trading logic.

Carried-forward AO-018 documentation items are recorded as technical debt: unexpected exception mapping should be reviewed in a later correction or implementation phase, artifact format should be represented explicitly instead of inferred from URI-like values, and `artifact.uri` means a logical artifact reference rather than a filesystem path.

## BP-006 Provider Conformance Suite Baseline

BP-006 freezes the approved Provider Contract Conformance Test Suite after BP-005 and WO-019. The suite validates `BaseProvider`-compatible implementations using fake providers only. Full conformance is required for future production adapters; incomplete skeletons remain provisional and must not be treated as production-ready providers.

Carried-forward AO-019 documentation items are recorded as technical debt: add more failure-path tests for `resolve_symbol`, add more failure-path tests for `resolve_timeframe`, and keep production-adapter conformance requirements explicit.


## BP-007 Dukascopy Minimal Adapter Baseline

BP-007 freezes the approved Dukascopy minimal historical download capability after WO-020 PASS WITH MINOR CHANGES. The adapter supports only the controlled minimal path introduced in WO-020 using injected transport and mocked tests. It is not a production downloader and does not include parsing, archive writing, filesystem writes, database loading, bulk download, retry engine, threading, multiprocessing, or trading logic.

Carried-forward AO-020 documentation items are recorded as technical debt: stale WO-010 wording related to the Dukascopy minimal path should be kept aligned with WO-020 scope where documentation-only updates are allowed, Dukascopy-specific errors must remain subordinate to standard base provider exceptions, and `source_request_url` must never contain secrets.


## WO-021 Dukascopy Response Parser Contract

WO-021 adds a structural Dukascopy response parser contract with immutable parser models and Provider SDK-compatible parser errors. The parser accepts mappings or UTF-8 JSON bytes in the controlled `dukascopy_minimal_json_v1` format and performs structural validation only. It does not perform database loading, archive writing, CSV/Parquet export, feature generation, signal generation, provider communication, live network calls, or trading logic.


## BP-008 Dukascopy Parser Baseline

BP-008 freezes the approved Dukascopy Response Parser Contract after WO-021 PASS WITH MINOR CHANGES. The parser layer performs structural payload validation and immutable model normalization only. It does not include archive writing, filesystem writes, CSV/Parquet export, PostgreSQL loading, semantic OHLC validation, bulk pipeline execution, retry engine, threading, multiprocessing, or trading logic.

Carried-forward AO-021 documentation items are recorded as technical debt: decide whether `metadata.contract_version` must be explicitly required, keep the Dukascopy package docstring aligned with the parser's existence, and keep semantic OHLC validation clearly deferred to a later phase.


## BP-009 Archive Planning Layer Baseline

BP-009 freezes the approved Raw Archive Write Planning Layer after WO-022 PASS WITH MINOR CHANGES. The archive planning layer produces immutable, metadata-only write plans and logical archive references. It does not include archive writing, filesystem IO, checksum calculation, compression, PostgreSQL loading, retry engines, threading, multiprocessing, or trading logic.

Carried-forward AO-022 documentation items are recorded as technical debt: introduce a provider-neutral parsed response interface in a future phase, enrich `ArchiveWritePlanningFailed` with error category metadata, and continue preventing logical references from becoming filesystem paths without explicit implementation phases.


## BP-010 Raw Archive Writer Baseline

BP-010 freezes WO-023 after approval. The Raw Archive Writer layer includes the provider-independent storage abstraction, minimal local filesystem storage for tests/local contract verification, immutable write results, and immutable archive writer events.

Status: Baseline created on 2026-06-29.

Current test baseline: `232 passed`.

Explicitly excluded future work remains: checksum calculation, compression, retention, archive lifecycle management, PostgreSQL loading, bulk pipeline execution, retry engine, threading, multiprocessing, and trading logic.


## WO-024 Archive Integrity Verification

WO-024 adds provider-independent archive integrity verification for already-written artifacts. It validates artifact identity, SHA-256 checksum, file size, missing-file state, immutable integrity results, and immutable integrity events.

WO-024 does not include PostgreSQL loading, bulk pipeline execution, compression, retention, lifecycle management, provider communication, HTTP, threading, multiprocessing, or trading logic.

Current WO-024 test result is recorded in `docs/governance/WO_024_VALIDATION.md` after execution.


## BP-011 Archive Integrity Verification Baseline

BP-011 freezes WO-024 after approval. The Archive Integrity Verification layer validates already-written archive artifacts against manifests using SHA-256 checksum, file size, missing artifact, and logical identity checks.

Status: Baseline created on 2026-06-29.

Current test baseline: `239 passed`.

Carried-forward AO-024 documentation items are recorded as technical debt: streaming SHA-256 should replace read-all hashing in a future phase, explicit tests should be added for `artifact_id` and logical reference mismatches, and integrity failure events should gain structured `error_category` metadata.

## BP-012 Status

BP-012 freezes WO-025 Database Loader Foundation. Current project test baseline: `251 passed`. Database loading execution remains excluded: no PostgreSQL connection, SQL execution, COPY, UPSERT, INSERT/UPDATE/DELETE, transactions, connection pools, ORM persistence, filesystem IO, provider communication, threading, multiprocessing, or trading logic.

## BP-013 Status

BP-013 freezes WO-026 after approval. WO-026 implements the Database Session Boundary. It introduces metadata-only session configuration, session lifecycle state, immutable session metadata, and immutable session events. It does not execute SQL, manage transactions, connect to PostgreSQL, create connection pools, persist ORM objects, load data, communicate with providers, use filesystem IO, or implement trading logic.

Current project test result after WO-026: `259 passed`.


## BP-013 Baseline

BP-013 freezes the approved Database Session Boundary. Current project test baseline: `259 passed`. No SQL execution, COPY, UPSERT, INSERT, UPDATE, DELETE, transactions, connection pools, ORM persistence, data loading, provider communication, threading, multiprocessing, or trading logic is included.

- Phase 26 PostgreSQL Connection Adapter.

## WO-028 Database Load Executor Skeleton

WO-028 adds a metadata-only Database Load Executor Skeleton. It coordinates an explicitly approved `LoadPlan` with `DatabaseLoader`, `DatabaseSessionBoundary`, and `PostgresConnectionAdapter` lifecycle boundaries, then returns immutable execution results and events.

This phase does not execute SQL, COPY, UPSERT, INSERT, UPDATE, DELETE, transactions, schema creation, migrations, ORM persistence, retry engines, connection pooling policy, filesystem IO, provider communication, threading, multiprocessing, or trading logic.

Current WO-028 test result is recorded in `docs/governance/WO_028_VALIDATION.md`.
"# tadawl2027" 
