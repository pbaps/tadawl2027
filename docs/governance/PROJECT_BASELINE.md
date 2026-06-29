# Project Baseline

## Baseline Version

`trading_system_baseline_v1_0_BP_014`

## Governance Version

Governance v2.0

## Baseline Date

2026-06-29

## Baseline Source

Official BP-014 baseline after WO-027 approval, freezing the PostgreSQL Connection Adapter behind the approved Database Session Boundary.

## Current Approved Phases and Gates

| Phase / Order | Gate | Status | Notes |
|---|---|---|---|
| Phase 1 | GATE-WO-001 | PASS | Project foundation approved. |
| Phase 2A | GATE-WO-002 | PASS WITH MINOR CHANGES | Asset/data-source architecture approved with future documentation items. |
| Phase 2B | GATE-WO-003 | PASS WITH MINOR CHANGES | Official asset universe accepted; future provider verification remains. |
| Phase 3 / WO-004 | GATE-WO-004 | PASS WITH MINOR CHANGES | Database architecture approved with minor refinements. |
| CO-004 | GATE-CO-004 | PASS WITH MINOR CHANGES | Anti look-ahead, feature lineage, and retention ownership refinements accepted. |
| Phase 4 / WO-005 | GATE-WO-005 | FAIL | Initial schema implementation required correction. |
| CO-005 | GATE-CO-005 | PASS | Explicit Alembic migration and signal lineage corrections accepted. |
| GF-001 | GATE-GF-001 | PASS | Governance v2.0 established. |
| WO-006 | GATE-WO-006 | PASS WITH MINOR CHANGES | Historical Data Pipeline Architecture approved. |
| WO-007 | GATE-WO-007 | PASS WITH MINOR CHANGES | Canonical Market Data Contract Architecture approved. |
| WO-008 | GATE-WO-008 | PASS WITH MINOR CHANGES | Provider Interface Contracts approved. |
| WO-009 | GATE-WO-009 | PASS WITH MINOR CHANGES | Provider SDK Foundation approved. |
| WO-010 | GATE-WO-010 | PASS WITH MINOR CHANGES | Dukascopy adapter skeleton approved. |
| WO-011 | GATE-WO-011 | PASS WITH MINOR CHANGES | MetaTrader 5 adapter skeleton approved. |
| WO-012 | GATE-WO-012 | PASS WITH MINOR CHANGES | Yahoo Finance adapter skeleton approved. |
| BP-002 | GATE-BP-002 | BASELINE CREATED | Provider Layer frozen. |
| WO-013 | GATE-WO-013 | FAIL | Blocking lifecycle issue corrected by CO-013. |
| CO-013 | GATE-CO-013 | PASS | Corrected stale queued-job lifecycle behavior. |
| WO-014 | GATE-WO-014 | PASS WITH MINOR CHANGES | Historical Download Orchestrator approved. |
| WO-015 | GATE-WO-015 | PASS WITH MINOR CHANGES | Historical Download Execution Contract approved. |
| WO-016 | GATE-WO-016 | PASS WITH MINOR CHANGES | Raw Archive & Artifact Manifest Manager approved. |
| BP-003 | GATE-BP-003 | BASELINE CREATED | Download Foundation frozen. |
| WO-017 | GATE-WO-017 | PASS WITH MINOR CHANGES | Historical Download Worker Skeleton approved. |
| BP-004 | GATE-BP-004 | BASELINE CREATED | Execution Foundation frozen. |
| WO-018 | GATE-WO-018 | PASS WITH MINOR CHANGES | Provider Execution Bridge approved with non-blocking documentation items carried forward. |
| BP-005 | GATE-BP-005 | BASELINE CREATED | Execution Bridge layer frozen. |
| WO-019 | GATE-WO-019 | PASS WITH MINOR CHANGES | Provider Contract Conformance Test Suite approved; additional failure-path tests carried forward. |
| BP-006 | GATE-BP-006 | BASELINE CREATED | Provider Conformance Suite frozen. |
| WO-020 | GATE-WO-020 | PASS WITH MINOR CHANGES | Dukascopy minimal historical download adapter approved; production limitations carried forward. |
| BP-007 | GATE-BP-007 | BASELINE CREATED | Dukascopy Minimal Adapter frozen. |
| WO-021 | GATE-WO-021 | PASS WITH MINOR CHANGES | Dukascopy Response Parser Contract approved; production parser limitations carried forward. |
| BP-008 | GATE-BP-008 | BASELINE CREATED | Dukascopy Parser layer frozen. |
| WO-022 | GATE-WO-022 | PASS WITH MINOR CHANGES | Raw Archive Write Planning Layer approved; future archive execution and error metadata hardening carried forward. |
| BP-009 | GATE-BP-009 | BASELINE CREATED | Archive Planning Layer frozen. |
| WO-023 | GATE-WO-023 | PASS WITH MINOR CHANGES | Raw Archive Writer Minimal Implementation approved; archive lifecycle, checksum calculation, compression, and persistence remain future work. |
| BP-010 | GATE-BP-010 | BASELINE CREATED | Raw Archive Writer layer frozen. |
| WO-024 | GATE-WO-024 | PASS WITH MINOR CHANGES | Archive Integrity Verification approved; AO-024 items carried forward. |
| BP-011 | GATE-BP-011 | BASELINE CREATED | Archive Integrity Verification layer frozen. |
| WO-025 | GATE-WO-025 | PASS WITH MINOR CHANGES | Database Loader Foundation approved; AO-025 documentation items carried forward. |
| BP-012 | GATE-BP-012 | BASELINE CREATED | Database Loader Foundation frozen. |
| WO-026 | GATE-WO-026 | PASS WITH MINOR CHANGES | Database Session Boundary approved; AO-026 documentation-only items carried forward. |
| BP-013 | GATE-BP-013 | BASELINE CREATED | Database Session Boundary frozen. |
| WO-027 | GATE-WO-027 | PASS WITH MINOR CHANGES | PostgreSQL Connection Adapter approved; AO-027 non-blocking documentation items carried forward. |
| BP-014 | GATE-BP-014 | BASELINE CREATED | PostgreSQL Connection Adapter frozen. |

## Approved ADRs

| ADR | Decision | Stability |
|---|---|---|
| ADR-001 | UTC everywhere | Stable |
| ADR-002 | Canonical historical timeframe = `1m` | Stable |
| ADR-003 | Provider abstraction | Stable |
| ADR-004 | Raw data immutability | Stable |
| ADR-005 | Asset universe strategy | Stable |
| ADR-006 | Database schema separation | Stable |
| ADR-007 | Anti look-ahead fields | Stable |
| ADR-008 | Feature lineage | Stable |
| ADR-009 | Alembic explicit migrations | Stable |
| ADR-010 | Historical pipeline provider adapters | Stable |
| ADR-011 | Raw archive and staging file separation | Stable |
| ADR-012 | Idempotent historical download jobs | Stable |
| ADR-013 | Provider-independent error taxonomy | Stable |
| ADR-014 | Canonical market data contract | Stable |
| ADR-015 | Provider interface contract | Stable |
| ADR-016 | Provider capability model | Stable |
| ADR-017 | Provider SDK foundation | Stable |
| ADR-018 | Dukascopy adapter skeleton | Provisional |
| ADR-019 | MetaTrader 5 adapter skeleton | Provisional |
| ADR-020 | Yahoo Finance adapter skeleton | Provisional |
| ADR-021 | Download job lifecycle | Stable |
| ADR-022 | Historical download orchestration | Stable / Provisional |
| ADR-023 | Download execution contract | Stable |
| ADR-024 | Artifact manifest metadata contract | Stable |
| ADR-025 | Historical Download Worker Skeleton | Stable |
| ADR-026 | Provider Execution Bridge | Stable |
| ADR-027 | Provider Contract Conformance Suite | Stable |
| ADR-028 | Dukascopy Minimal Historical Download | Provisional |
| ADR-029 | Dukascopy Response Parser Contract | Provisional |
| ADR-030 | Archive Write Planning | Stable |
| ADR-031 | Raw Archive Writer | Provisional |
| ADR-032 | Archive Integrity Verification | Stable |
| ADR-033 | Database Loader Foundation | Stable |
| ADR-034 | Database Session Boundary | Stable |
| ADR-035 | PostgreSQL Connection Adapter | Stable |
| ADR-034 | Database Session Boundary | Stable |
| ADR-033 | Database Loader Foundation | Stable |
| ADR-032 | Archive Integrity Verification | Stable |

## Current Architecture Status

- Phase 1 project foundation is approved.
- Phase 2A asset/data-source architecture is approved with minor carried-forward items.
- Phase 2B official asset universe is populated and approved with minor carried-forward verification work.
- Phase 3 database architecture is approved with CO-004 refinements.
- Phase 4 SQLAlchemy/Alembic schema implementation is approved through CO-005.
- Governance v2.0 is established by GF-001.
- Phase 5 through Phase 7 establish historical pipeline, market data contract, and provider interface contract architecture.
- Phase 8 through Phase 11 establish the Provider SDK and provider skeleton layer.
- BP-002 freezes the Provider Layer.
- Phase 12 / WO-013 Historical Download Job Manager is corrected by CO-013 and approved for subsequent download-foundation work.
- Phase 13 / WO-014 Historical Download Orchestrator is approved with minor changes.
- Phase 14 / WO-015 Historical Download Execution Contract is approved with minor changes.
- Phase 15 / WO-016 Raw Archive & Artifact Manifest Manager is approved with minor changes.
- BP-003 freezes the Download Foundation.
- Phase 16 / WO-017 Historical Download Worker Skeleton is approved with minor changes.
- BP-004 freezes the Execution Foundation, including the Download Foundation, Worker Skeleton, Provider Layer, Database Layer, and Governance v2.0.
- Phase 17 / WO-018 Provider Execution Bridge is approved with minor changes.
- BP-005 freezes the Execution Bridge layer, including Download Foundation, Worker Skeleton, Provider Execution Bridge, Provider Layer, Database Layer, and Governance v2.0.
- Phase 18 / WO-019 Provider Contract Conformance Test Suite is approved with minor carried-forward failure-path testing items.
- BP-006 freezes the Provider Conformance Suite together with Provider SDK, Provider Skeletons, Download Foundation, Execution Bridge, Database Layer, Contracts, and Governance v2.0.
- WO-020 Dukascopy Minimal Historical Download Adapter is approved with minor changes and remains a controlled, non-production provider execution proof.
- BP-007 freezes the approved Dukascopy Minimal Adapter together with Governance v2.0, Provider SDK, Provider Conformance Suite, Download Foundation, Execution Bridge, Database Layer, and Contracts.
- WO-021 Dukascopy Response Parser Contract is approved with minor changes and frozen by BP-008.
- WO-022 Raw Archive Write Planning Layer is approved with minor changes and frozen by BP-009.
- WO-023 Raw Archive Writer Minimal Implementation is approved with minor changes and frozen by BP-010.
- WO-024 Archive Integrity Verification is approved with minor changes and frozen by BP-011.
- WO-025 Database Loader Foundation is approved with minor changes and frozen by BP-012.
- WO-026 Database Session Boundary is approved with minor changes and frozen by BP-013.
- WO-027 PostgreSQL Connection Adapter is approved with minor changes and frozen by BP-014.

## Baseline Validation

BP-014 validation status: `275 collected`; WO-027 direct tests passed.

## Explicitly Excluded Future Work

- Actual download execution.
- Provider API communication.
- HTTP clients.
- Filesystem archive writes.
- CSV or Parquet export workflows and complete production parser behavior.
- PostgreSQL loading.
- Worker pools, retry schedulers, thread pools, process pools, or distributed execution.
- Trading logic, feature computation, and signal generation.


## BP-005 Update

BP-005 freezes WO-018 after approval. The Provider Execution Bridge is provider-neutral and invokes `BaseProvider` contract methods abstractly. No real provider downloads, HTTP, filesystem IO, parsing, persistence, or trading logic are included.

Status: Baseline created.

## BP-006 Update

BP-006 freezes WO-019 after approval. The Provider Contract Conformance Test Suite is included as a reusable validation framework using fake providers only. It does not add provider runtime communication, downloads, filesystem IO, parsing, PostgreSQL loading, or trading logic.

Status: Baseline created.

## WO-019 ADR Addendum

| ADR | Decision | Stability |
|---|---|---|
| ADR-027 | Provider Contract Conformance Suite | Stable |
| ADR-028 | Dukascopy Minimal Historical Download | Provisional |
| ADR-029 | Dukascopy Response Parser Contract | Provisional |
| ADR-030 | Archive Write Planning | Stable |
| ADR-031 | Raw Archive Writer | Provisional |
| ADR-032 | Archive Integrity Verification | Stable |
| ADR-033 | Database Loader Foundation | Stable |
| ADR-034 | Database Session Boundary | Stable |
| ADR-035 | PostgreSQL Connection Adapter | Stable |
| ADR-034 | Database Session Boundary | Stable |
| ADR-033 | Database Loader Foundation | Stable |
| ADR-032 | Archive Integrity Verification | Stable |

## WO-020 Minimal Dukascopy Download Addendum

WO-020 adds the first controlled provider execution capability: a minimal Dukascopy historical request path using injected transport and mocked tests. This is not a production downloader and does not add parsing, archive writing, database loading, bulk downloads, threading, multiprocessing, or trading logic. Gate status is PASS WITH MINOR CHANGES.


## BP-007 Update

BP-007 freezes WO-020 after approval. The Dukascopy minimal historical download adapter remains intentionally limited to injected transport, controlled request construction, provider artifact metadata, and mocked tests. It does not include response parsing, archive writing, filesystem writes, PostgreSQL loading, bulk download, retry engine, threading, multiprocessing, or trading logic.

Status: Baseline created.


## WO-021 Dukascopy Parser Contract Addendum

WO-021 introduces a structural parser contract for controlled Dukascopy response payloads. It adds ADR-029, parser models, parser errors, parser tests, and validation documentation. It does not add archive writing, filesystem writes, database loading, provider communication, feature generation, signal generation, or trading logic.

Status: PASS WITH MINOR CHANGES; frozen by BP-008.


## BP-008 Update

BP-008 freezes WO-021 after approval. The Dukascopy parser contract is included as a structural validation and immutable normalization layer only. It does not add archive writing, filesystem writes, CSV/Parquet export, PostgreSQL loading, semantic OHLC validation, bulk pipeline execution, retry engine, concurrency, or trading logic.

Status: Baseline created.


## WO-022 Raw Archive Write Planning Layer Addendum

WO-022 adds immutable metadata-only archive write plans that bridge validated parser output, provider artifact metadata, and archive manifests. It does not add filesystem writes, directory creation, archive creation, checksum calculation, PostgreSQL loading, provider communication, parsing changes, concurrency, or trading logic.

Status: PASS WITH MINOR CHANGES; frozen by BP-009.


## BP-009 Update

BP-009 freezes WO-022 after approval. The Archive Planning Layer is metadata-only and produces immutable logical write plans without archive writing, filesystem IO, checksum calculation, compression, PostgreSQL loading, concurrency, or trading logic.

Status: Baseline created.


## WO-023 Current Addition

- Phase 22 Raw Archive Writer Minimal Implementation adds a provider-independent storage abstraction, minimal local filesystem storage for tests/local contract verification, immutable archive write results, and immutable archive writer events.
- WO-023 does not include checksum calculation, compression, retention, archive lifecycle, PostgreSQL loading, bulk pipeline execution, retries, concurrency, or trading logic.


## BP-010 Update

BP-010 freezes WO-023 after approval. The Raw Archive Writer layer includes the approved storage abstraction, minimal local filesystem storage for tests/local contract verification, immutable archive write results, and archive writer events. It does not include checksum calculation, compression, retention, archive lifecycle management, PostgreSQL loading, bulk pipeline execution, retry engines, threading, multiprocessing, or trading logic.

Status: Baseline created on 2026-06-29.


## WO-024 Current Addition

WO-024 adds archive integrity verification for already-written raw archive artifacts. The implementation verifies SHA-256 checksum, file size, missing artifact state, and identity consistency between `ArchiveWriteResult` and `ArchiveManifest`.

WO-024 does not include PostgreSQL loading, bulk pipeline execution, compression, retention, lifecycle management, provider communication, HTTP, threading, multiprocessing, or trading logic.


## BP-011 Archive Integrity Verification Baseline

BP-011 freezes WO-024 after approval. The Archive Integrity Verification layer includes provider-independent verification for already-written artifacts, immutable integrity results, integrity events, SHA-256 checksum verification, file size validation, missing artifact detection, and logical identity validation.

Status: Baseline created on 2026-06-29.

Current test baseline: `239 passed`.

Explicitly excluded future work remains: SQL execution, COPY, UPSERT, INSERT, UPDATE, DELETE, transactions, connection pools, ORM persistence, filesystem IO outside approved archive writer tests, provider communication outside approved minimal Dukascopy boundary, threading, multiprocessing, trading logic, and WO-028 or later phase work.

## BP-012 Update

BP-012 freezes the approved WO-025 Database Loader Foundation. The loader foundation contains immutable load contracts, load plans, loader events, and a preparation boundary only. It excludes SQL execution, PostgreSQL connections, COPY, UPSERT, INSERT/UPDATE/DELETE, transactions, connection pools, ORM persistence, filesystem IO, provider communication, threading, multiprocessing, and trading logic.

## WO-026 Update

WO-026 implements the Database Session Boundary on top of BP-012. The boundary provides immutable configuration, immutable session metadata, metadata-only open/close lifecycle events, and lifecycle validation. It excludes SQL execution, PostgreSQL connection execution, COPY, UPSERT, INSERT, UPDATE, DELETE, transaction management, connection pools, ORM persistence, filesystem IO, provider communication, threading, multiprocessing, and trading logic.

Current test result after WO-026: `259 passed`.


## BP-013 Update

BP-013 freezes the approved WO-026 Database Session Boundary. The boundary includes metadata-only session configuration, session metadata, open/close lifecycle, and session events. It does not include concrete PostgreSQL connection adapters, SQL execution, COPY, UPSERT, INSERT, UPDATE, DELETE, transactions, connection pools, ORM persistence, data loading, provider communication, threading, multiprocessing, or trading logic.

Current test baseline: `259 passed`.

## WO-027 PostgreSQL Connection Adapter Addendum

WO-027 implements the PostgreSQL Connection Adapter behind the approved Database Session Boundary. The adapter provides sanitized PostgreSQL configuration, SQLAlchemy engine creation via injectable factory, connection open/close lifecycle, health status reporting, immutable metadata/events, and password redaction.

WO-027 does not include data loading, business SQL, COPY, UPSERT, INSERT, UPDATE, DELETE, transactions, connection pooling policy, ORM persistence, schema creation, migrations, provider communication, threading, multiprocessing, or trading logic.

Status: PASS WITH MINOR CHANGES; frozen by BP-014.

## BP-014 Update

BP-014 freezes the approved WO-027 PostgreSQL Connection Adapter. The baseline includes Governance v2.0, Database Loader Foundation, Database Session Boundary, PostgreSQL Connection Adapter, Archive Layer, Download Foundation, Provider Layer, Contracts, SQLAlchemy schema models, Alembic migrations, and approved configuration.

Current test status: `275 collected`; WO-027 direct tests passed.

Explicitly excluded future work remains: Database Load Plan Executor, SQL execution, COPY, UPSERT, INSERT, UPDATE, DELETE, transactions, connection pooling policy, ORM persistence, schema creation, migrations, provider communication, threading, multiprocessing, and trading logic.

## WO-028 Database Load Executor Skeleton Addendum

WO-028 implements the Database Load Plan Executor Skeleton on top of BP-014. The executor coordinates validated and explicitly approved `LoadPlan` objects with the `DatabaseLoader`, `DatabaseSessionBoundary`, and `PostgresConnectionAdapter` lifecycle boundaries.

The scope is orchestration-only: session open/close, connection open/health/close, load preparation validation, immutable execution result generation, and immutable execution events.

WO-028 does not include SQL execution, COPY, UPSERT, INSERT, UPDATE, DELETE, transactions, schema creation, migrations, ORM persistence, retry engines, connection pooling policy, filesystem IO, provider communication, threading, multiprocessing, or trading logic.
