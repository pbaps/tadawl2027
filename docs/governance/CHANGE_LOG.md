# Change Log

## Baseline v1.0 - 2026-06-28

- Created official baseline package after CO-005 PASS.
- Included source code, configs, tests, Alembic files, SQLAlchemy models, phase documentation, governance documents, ADRs, gate history, and technical debt register.
- Historical validation result at that stage: `69 passed`.

## Governance v2.0 / GF-001 - 2026-06-28

- Normalized engineering specification with objectives, engineering principles, coding standards, architecture principles, testing standards, documentation standards, and governance version.
- Normalized project baseline to identify approved phases, approved ADRs, baseline version, and current architecture status.
- Normalized gate history format with Gate ID, related WO/CO, status, date placeholder, and notes.
- Normalized technical debt register with Debt ID, description, introduced-in source, impact, planned resolution, and status.
- Normalized requirements traceability from requirement to ADR, Work Order, tests, and Gate.
- Reviewed ADRs and added required Context, Decision, Consequences, and Stability sections.
- Added `GOVERNANCE_VERSION.md` for Governance v2.0.

## Phase 5 / WO-006 - 2026-06-28

- Added historical data pipeline architecture documentation.
- Added ADR-010 through ADR-013 for provider adapters, raw archive/staging separation, idempotent download jobs, and provider-independent error taxonomy.
- Updated project baseline, gate history, requirements traceability, and README for WO-006 documentation scope.
- Added WO-006 validation report.
- Preserved application code, SQLAlchemy models, Alembic migrations, database schemas, configs, and tests unchanged.
- Historical validation result at that stage: `69 passed`.

## Phase 6 / WO-007 - 2026-06-28

- Added canonical market data contract documentation for candles, ticks, time, volume, quality status, nullability, metadata, versioning, and validation expectations.
- Added ADR-014 for the canonical market data contract decision.
- Updated project baseline, gate history, requirements traceability, and README for WO-007 documentation scope.
- Added WO-007 validation report.
- Preserved application code, SQLAlchemy models, Alembic migrations, database schemas, configs, and tests unchanged.
- Historical validation result at that stage: `69 passed`.


## 2026-06-28 - WO-008 Phase 7 Provider Interface Contracts

- Added `docs/contracts/PROVIDER_INTERFACE_CONTRACT.md`.
- Added ADR-015 for the provider interface contract.
- Added ADR-016 for the provider capability model.
- Added `docs/governance/WO_008_VALIDATION.md`.
- Updated minimum required governance files.
- Confirmed source code, tests, configs, SQLAlchemy models, and Alembic migrations remain unchanged.


## 2026-06-28 - WO-009 Phase 8 Provider SDK Foundation

- Added shared provider SDK foundation under `src/trading_system/providers/base/`.
- Added abstract provider interface, provider capability model, normalized exceptions, health model, shared immutable provider types, symbol mapping types, and timeframe mapping types.
- Added provider SDK foundation tests.
- Added `docs/phase_8/PROVIDER_SDK_FOUNDATION.md`.
- Added ADR-017 for the Provider SDK Foundation.
- Added `docs/governance/WO_009_VALIDATION.md`.
- Confirmed no concrete provider, downloader, parser, database loader, feature computation, signal generation, or trading logic was introduced.
- Historical test result at that stage: `83 passed`.

## 2026-06-28 - WO-010 Phase 9 Dukascopy Adapter Skeleton

- Added `src/trading_system/providers/dukascopy/` adapter skeleton package.
- Added a concrete `DukascopyProvider` inheriting from the shared Provider SDK Foundation.
- Added static Dukascopy capability declaration, representative symbol mapping infrastructure, representative timeframe mapping infrastructure, and skeleton health integration.
- Added `tests/providers/test_dukascopy_adapter.py`.
- Added `docs/phase_9/DUKASCOPY_ADAPTER_SKELETON.md`.
- Added ADR-018 for the Dukascopy adapter skeleton.
- Added `docs/governance/WO_010_VALIDATION.md`.
- Confirmed no network communication, downloader, parser, database loader, authentication, feature computation, signal generation, or trading logic was introduced.
- Historical test result at that stage: `93 passed`.

## 2026-06-28 - WO-011 Phase 10 MetaTrader 5 Adapter Skeleton

- Added `src/trading_system/providers/mt5/` adapter skeleton package.
- Added a concrete `MT5Provider` inheriting from the shared Provider SDK Foundation.
- Added static MT5 capability declaration, representative symbol mapping infrastructure, representative timeframe mapping infrastructure, and skeleton health integration.
- Added `tests/providers/test_mt5_adapter.py`.
- Added `docs/phase_10/MT5_ADAPTER_SKELETON.md`.
- Added ADR-019 for the MetaTrader 5 adapter skeleton.
- Added `docs/governance/WO_011_VALIDATION.md`.
- Confirmed no MetaTrader5 import, terminal communication, downloader, parser, database loader, authentication, feature computation, signal generation, or trading logic was introduced.
- Historical test result at that stage: `103 passed`.


## 2026-06-28 - WO-012 Phase 11 Yahoo Finance Adapter Skeleton

- Added `src/trading_system/providers/yahoo/` adapter skeleton package.
- Added a concrete `YahooFinanceProvider` inheriting from the shared Provider SDK Foundation.
- Added static provisional Yahoo Finance capability declaration, representative symbol mapping infrastructure, representative timeframe mapping infrastructure, and skeleton health integration.
- Added `tests/providers/test_yahoo_adapter.py`.
- Added `docs/phase_11/YAHOO_ADAPTER_SKELETON.md`.
- Added ADR-020 for the Yahoo Finance adapter skeleton.
- Added `docs/governance/WO_012_VALIDATION.md`.
- Confirmed no Yahoo Finance communication, third-party Yahoo client import, downloader, parser, database loader, authentication, feature computation, signal generation, or trading logic was introduced.
- Current BP-002 test baseline: `113 passed`.


## 2026-06-28 - BP-002 Provider Layer Baseline

- Created `docs/governance/BASELINE_BP_002.md`.
- Updated gate statuses through WO-012 to approved baseline state.
- Normalized README validation references to current project test baseline: `113 passed`.
- Confirmed no changes to `src/`, `tests/`, `alembic/`, or `configs/`.
- Created package `trading_system_baseline_v1_0_BP_002.zip`.

## 2026-06-28 - WO-013 Historical Download Job Manager

- Added provider-independent historical download job model, state machine, queue, manager, and event records.
- Added Phase 12 documentation and ADR-021.
- Added job manager tests.
- Full test result after WO-013: `124 passed`.
- No provider communication, downloader execution, parsing, database loading, concurrency, or trading logic was added.


## 2026-06-28 - CO-013 Historical Download Job Manager Correction

- Fixed stale queue-entry handling in `HistoricalDownloadJobManager.dequeue()`.
- Cancelled queued jobs can no longer be moved to running from queued snapshots.
- Added regression tests for cancellation, stale queue skipping, event ordering, and valid queue behavior.
- Full test result after CO-013: `129 passed`.
- No downloader, provider communication, parsing, database interaction, threading, multiprocessing, feature computation, signal generation, or trading logic was added.


## 2026-06-28 - WO-014 Historical Download Orchestrator

- Added provider-independent Historical Download Orchestrator.
- Added static provider selector based on provider capabilities and priority policy.
- Added logical in-memory provider reservation model.
- Added immutable orchestration events.
- Added orchestrator tests.
- Added Phase 13 documentation and ADR-022.
- Full test result after WO-014: `138 passed`.
- No downloader, provider communication, parsing, database interaction, threading, multiprocessing, feature computation, signal generation, or trading logic was added.

## 2026-06-28 - WO-015 Phase 14 Historical Download Execution Contract

- Added provider-neutral historical download execution contract objects.
- Added immutable request, result, artifact metadata, execution status, and error representation records.
- Added contract validation tests for UTC timestamps, date ranges, timing consistency, immutability, artifact metadata, and forbidden side effects.
- Added `docs/phase_14/HISTORICAL_DOWNLOAD_EXECUTION_CONTRACT.md`.
- Added ADR-023 for the Download Execution Contract.
- Added `docs/governance/WO_015_VALIDATION.md`.
- Confirmed no downloader, provider communication, HTTP, parser, filesystem storage, PostgreSQL, concurrency, feature computation, signal generation, or trading logic was introduced.
- Full test result after WO-015: `149 passed`.



## 2026-06-28 - WO-016 Phase 15 Raw Archive & Artifact Manifest Manager

- Added metadata-only raw archive manifest objects.
- Added provider-independent logical archive layout rules.
- Added checksum syntax value objects for SHA-256 and legacy MD5.
- Added artifact manifest validation helpers.
- Added `tests/download/test_archive_manifest.py`.
- Added `docs/phase_15/RAW_ARCHIVE_AND_ARTIFACT_MANIFEST.md`.
- Added ADR-024 for the Artifact Manifest Metadata Contract.
- Added `docs/governance/WO_016_VALIDATION.md`.
- Confirmed no filesystem writes, directory creation, archive creation, downloads, provider runtime, HTTP, parsing, PostgreSQL, concurrency, feature computation, signal generation, or trading logic was introduced.
- Full test result after WO-016: `159 passed`.


## Baseline BP-003 - 2026-06-28

- Created official Download Foundation baseline package after approval of WO-013/CO-013, WO-014, WO-015, and WO-016.
- Updated gate history to mark WO-014, WO-015, and WO-016 as PASS WITH MINOR CHANGES and WO-013 as resolved through CO-013 PASS.
- Added `BASELINE_BP_003.md` manifest.
- Updated README and governance references to current test baseline: `159 passed`.
- Removed pending-review ambiguity for the frozen Download Foundation scope.
- No application source, tests, Alembic migrations, configs, provider layer, approved contracts, provider communication, downloader, parser, filesystem archive writer, PostgreSQL loader, concurrency, or trading logic was modified.

## 2026-06-28 - WO-017 Historical Download Worker Skeleton

- Added provider-independent historical download worker skeleton.
- Added worker lifecycle state machine and immutable worker events.
- Added ADR-025 and Phase 16 documentation.
- Added worker tests.
- Current test result: `170 passed`.
- No provider communication, downloader execution, filesystem IO, parsing, persistence, concurrency, or trading logic was added.


## Baseline BP-004 - 2026-06-28

- Created official Execution Foundation baseline package after approval of BP-003 and WO-017.
- Updated gate history to mark WO-017 as PASS WITH MINOR CHANGES and BP-004 as BASELINE CREATED.
- Added `BASELINE_BP_004.md` manifest.
- Updated README and governance references to current test baseline: `170 passed`.
- Removed outdated statements that excluded WO-017 from the current baseline.
- Clarified Phase 16 documentation for Worker Skeleton result `started_at` semantics.
- Recorded `WorkerPreparing` as a future consideration only, not current scope.
- No Provider Execution Bridge, provider communication, downloader, HTTP, filesystem archive writer, parser, PostgreSQL loader, concurrency, or trading logic was added.

## 2026-06-28 — WO-018

- Added provider-neutral Provider Execution Bridge.
- Added bridge events, tests, phase documentation, ADR-026, and WO-018 validation record.
- No real provider downloads, HTTP, filesystem IO, parsing, PostgreSQL loading, threading, multiprocessing, or trading logic added.
- Test baseline updated to `178 passed`; WO-018 later frozen by BP-005 after approval.


## 2026-06-28 - BP-005 Baseline

- Created `trading_system_baseline_v1_0_BP_005.zip`.
- Froze the approved Provider Execution Bridge after WO-018.
- Updated gate status for WO-018 to PASS WITH MINOR CHANGES.
- Updated current project test baseline to `178 passed`.
- Recorded AO-018 non-blocking documentation items as carried-forward technical debt.
- No source code, tests, configs, SQLAlchemy models, Alembic migrations, contracts, provider skeletons, download foundation, worker skeleton, or execution bridge code changed.

## 2026-06-28 – WO-019 Provider Contract Conformance Test Suite

- Added reusable provider conformance validator and rules.
- Added fake-provider conformance tests.
- Added ADR-027 and Phase 18 documentation.
- No provider functionality, downloader, IO, database, parsing, or trading logic added.

## 2026-06-28 - BP-006 Baseline

- Created `trading_system_baseline_v1_0_BP_006.zip`.
- Froze the approved Provider Contract Conformance Test Suite after WO-019 approval.
- Updated gate status for WO-019 to PASS WITH MINOR CHANGES.
- Updated current project test baseline to `189 passed`.
- Recorded AO-019 non-blocking documentation items as carried-forward technical debt.
- No Provider SDK, provider skeletons, provider conformance code, SQLAlchemy models, Alembic migrations, configs, approved contracts, download foundation components, worker skeleton, execution bridge code, provider communication, downloader, parser, PostgreSQL loader, concurrency, or trading logic changed.

## 2026-06-28 – WO-020 – Dukascopy Minimal Historical Download

- Added a minimal Dukascopy client abstraction with injected transport.
- Implemented a controlled `EURUSD` / `1m` metadata-only historical request path.
- Added mocked transport tests for request construction, success metadata, unsupported symbol/timeframe/range, and provider error mapping.
- Added ADR-028 and Phase 19 documentation.
- Full project test result: `198 passed`.


## 2026-06-28 - Baseline BP-007

- Created `docs/governance/BASELINE_BP_007.md`.
- Updated gate history to mark WO-020 as PASS WITH MINOR CHANGES and BP-007 as BASELINE CREATED.
- Updated README and governance references to current project test baseline: `198 passed`.
- Recorded AO-020 carried-forward documentation items: stale WO-010 wording cleanup where documentation-only, standardization of Dukascopy-specific errors under base provider exceptions, and the requirement that `source_request_url` never contain secrets.
- Confirmed protected implementation components remain unchanged.
- Created package `trading_system_baseline_v1_0_BP_007.zip`.


## 2026-06-28 – WO-021 – Dukascopy Response Parser Contract

- Added Dukascopy response parser contract for controlled structured payloads.
- Added immutable parser models and provider SDK-compatible parser errors.
- Added static payload tests for valid parsing, malformed payloads, missing fields, unsupported formats, timestamp consistency, immutability, and secret-safe `source_request_url` metadata.
- Added ADR-029 and Phase 20 documentation.
- No database loading, archive writing, CSV/Parquet export, feature generation, signal generation, retry engine, provider communication, live network calls, or trading logic added.
- Full project test result: `212 passed`.


## 2026-06-28 - Baseline BP-008

- Created `trading_system_baseline_v1_0_BP_008.zip`.
- Froze the approved Dukascopy Response Parser Contract after WO-021 approval.
- Updated gate status for WO-021 to PASS WITH MINOR CHANGES.
- Updated current project test baseline to `212 passed`.
- Recorded AO-021 non-blocking documentation items as carried-forward technical debt.
- No Provider SDK, provider skeleton behavior, provider conformance suite, Dukascopy minimal adapter behavior, Dukascopy parser behavior, Execution Bridge, SQLAlchemy models, Alembic migrations, configs, approved contracts, archive writer, filesystem writer, CSV/Parquet export, PostgreSQL loader, semantic OHLC validation, bulk pipeline, retry engine, concurrency, or trading logic changed.


## 2026-06-28 – WO-022 – Raw Archive Write Planning Layer

- Added provider-independent archive write planning objects.
- Added immutable planned artifact, planned location, archive write plan, and archive write planning event records.
- Added metadata-only compatibility validation between provider artifacts, parsed Dukascopy responses, and archive manifests.
- Added ADR-030, Phase 21 documentation, and WO-022 validation record.
- No filesystem writes, directory creation, archive creation, checksum calculation, PostgreSQL loading, provider communication, parsing changes, concurrency, or trading logic added.
- Full project test result: `221 passed`.


## 2026-06-28 - Baseline BP-009

- Created `docs/governance/BASELINE_BP_009.md`.
- Froze the approved Raw Archive Write Planning Layer after WO-022 approval.
- Updated gate status for WO-022 to PASS WITH MINOR CHANGES and added BP-009 baseline gate.
- Updated current project test baseline to `221 passed`.
- Recorded AO-022 non-blocking documentation items as carried-forward technical debt.
- No Provider SDK, provider skeletons, provider conformance suite, Dukascopy adapter, Dukascopy parser, archive planning layer, Execution Bridge, SQLAlchemy models, Alembic migrations, configs, approved contracts, archive writer, filesystem IO, checksum calculation, compression, PostgreSQL loader, concurrency, or trading logic changed.


## 2026-06-28 – WO-023 – Raw Archive Writer Minimal Implementation

- Added provider-independent storage abstraction and minimal local filesystem implementation for tests/local contract verification.
- Added `RawArchiveWriter` to execute approved `ArchiveWritePlan` objects with byte payloads through injected storage.
- Added immutable write result and archive writer event records.
- Added tests for successful writes, directory creation, overwrite policy, invalid paths, storage failures, immutability, and forbidden-scope checks.
- Added ADR-031, Phase 22 documentation, and WO-023 validation record.
- No checksum calculation, compression, retention, archive lifecycle, PostgreSQL loading, bulk pipeline, retry engine, concurrency, provider communication, or trading logic added.
- Full project test result: `232 passed`.


## 2026-06-29 - Baseline BP-010

- Created `docs/governance/BASELINE_BP_010.md`.
- Updated WO-023 gate status to PASS WITH MINOR CHANGES.
- Froze the Raw Archive Writer layer after WO-023 approval.
- Recorded AO-023 carried-forward non-blocking documentation items.
- Updated current project test baseline to `232 passed`.
- No source, test, config, SQLAlchemy model, Alembic migration, approved contract, or raw archive writer code behavior was changed.


## 2026-06-29 – WO-024 – Archive Integrity Verification

- Added provider-independent archive integrity verifier.
- Added immutable integrity result models and archive integrity events.
- Added SHA-256 checksum verification, file size validation, logical artifact identity validation, and missing artifact detection.
- Added ADR-032, Phase 23 documentation, and WO-024 validation record.
- No PostgreSQL loading, bulk pipeline, compression, retention, lifecycle management, provider communication, HTTP, threading, multiprocessing, or trading logic added.
- Full project test result: `239 passed`.


## 2026-06-29 - Baseline BP-011

- Created `docs/governance/BASELINE_BP_011.md`.
- Updated WO-024 gate status to PASS WITH MINOR CHANGES.
- Froze the Archive Integrity Verification layer after WO-024 approval.
- Recorded AO-024 carried-forward non-blocking documentation items.
- Updated current project test baseline to `239 passed`.
- No source, test, config, SQLAlchemy model, Alembic migration, approved contract, archive writer, or archive integrity verifier behavior was changed.

## 2026-06-29 - WO-025 Database Loader Foundation

- Added immutable database loader foundation contracts, plans, events, and abstract preparation boundary.
- Added ADR-033 and Phase 24 documentation.
- Added tests for loader contracts, plan validation, immutability, and forbidden-scope checks.
- No database execution, COPY, UPSERT, connection, ORM persistence, filesystem IO, provider communication, concurrency, or trading logic was added.

## 2026-06-29 - BP-012 Database Loader Foundation Baseline

- Created `docs/governance/BASELINE_BP_012.md`.
- Updated gate status for WO-025 to PASS WITH MINOR CHANGES.
- Updated current project test baseline to `251 passed`.
- Recorded AO-025 carried-forward documentation items as technical debt.
- Performed package cleanup and baseline validation without functional changes.


## 2026-06-29 - WO-026 Database Session Boundary

- Added immutable database session configuration, metadata, events, and lifecycle boundary.
- Added ADR-034 and Phase 25 documentation.
- Added tests for session lifecycle, invalid transitions, immutability, UTC timestamps, and forbidden-scope checks.
- No SQL execution, PostgreSQL loading, COPY, UPSERT, transactions, connection pools, ORM persistence, filesystem IO, provider communication, concurrency, or trading logic was added.


## 2026-06-29 - Baseline BP-013

- Created `docs/governance/BASELINE_BP_013.md`.
- Updated gate status for WO-026 to PASS WITH MINOR CHANGES.
- Froze the Database Session Boundary after WO-026 approval.
- Updated current project test baseline to `259 passed`.
- Recorded AO-026 carried-forward documentation items as technical debt.
- Performed package cleanup and baseline validation without functional changes.

## 2026-06-29 - WO-027 PostgreSQL Connection Adapter

- Added PostgreSQL-specific connection lifecycle adapter behind the approved Database Session Boundary.
- Added immutable PostgreSQL connection configuration, metadata, health status, and event models.
- Added mocked/fake-based tests for engine creation isolation, connection lifecycle, health checks, redaction, immutability, and forbidden execution boundaries.
- Added ADR-035 and Phase 26 documentation.
- Full test result after WO-027: `275 passed`.
- No database loading, business SQL, schema changes, transactions, connection pooling policy, ORM persistence, threading, multiprocessing, or trading logic was added.

## 2026-06-29 - BP-014 Baseline

- Created BP-014 baseline package after WO-027 approval.
- Froze PostgreSQL Connection Adapter components.
- Updated gate history through `WO-027: PASS WITH MINOR CHANGES`.
- Recorded AO-027 documentation-only carried-forward items.
- Current test status: `275 collected`; WO-027 direct tests passed.

## 2026-06-29 - WO-028 Database Load Executor Skeleton

- Added metadata-only Database Load Executor Skeleton.
- Added immutable load execution result models and execution events.
- Added tests for successful preparation lifecycle, invalid plan rejection, adapter failure handling, immutability, lifecycle ordering, and forbidden-scope checks.
- Added ADR-036 and Phase 27 documentation.
- No SQL execution, COPY, UPSERT, INSERT, UPDATE, DELETE, transactions, schema creation, migrations, ORM persistence, retry engine, connection pooling policy, filesystem IO, provider communication, threading, multiprocessing, or trading logic was added.
