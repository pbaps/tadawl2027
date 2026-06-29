# Technical Debt Register

| Debt ID | Description | Introduced In | Impact | Planned Resolution | Status |
|---|---|---|---|---|---|
| TD-001 | Formal session/calendar policy is still required for weekly and monthly aggregation. | Phase 2A / WO-002 | Higher-timeframe aggregation may be ambiguous across asset classes and exchanges. | Define calendar/session policy before production aggregation workflows. | Carried forward |
| TD-002 | Actual provider data availability has not been verified against Dukascopy, MT5, Yahoo Finance, or paid alternatives. | Phase 2B / WO-003 | Feasibility matrix remains architectural rather than operational. | Verify provider coverage during approved provider/data-access phase. | Carried forward |
| TD-003 | Official CFTC commodity code mapping remains incomplete. | Phase 2A / WO-002 | CFTC-linked analytics cannot rely on finalized mappings yet. | Review official CFTC references and update mappings under an approved data/reference task. | Carried forward |
| TD-004 | Physical PostgreSQL partitioning is architected but not implemented. | Phase 3 / WO-004 | Large historical tables may require physical design before production-scale ingestion. | Implement partitioning in a future schema/migration order when authorized. | Carried forward |
| TD-005 | Retention policies are documented but not operationally enforced. | CO-004 | Storage lifecycle behavior is not automated. | Add configurable retention enforcement in a future operations/data-management phase. | Carried forward |
| TD-006 | Initial migration has metadata-level validation but has not been executed against a live PostgreSQL instance in this baseline. | Phase 4 / CO-005 | Production deployment risk remains until live PostgreSQL validation is performed. | Execute migration in isolated PostgreSQL test environment under an approved validation/deployment task. | Carried forward |
| TD-007 | Governance versioning is initialized but future governance change approval workflow is not automated. | GF-001 | Governance updates still depend on manual review and gate discipline. | Introduce governance change checklist and automation only if approved later. | Open |


## BP-002 Debt Review - 2026-06-28

No new technical debt was introduced by BP-002. Existing carried-forward debt remains unchanged. Provider capability and mapping verification, live PostgreSQL validation, calendar/session policy, retention enforcement, and real provider communication remain future approved work.

## WO-013 Debt Review - 2026-06-28

No new technical debt introduced by WO-013. Persistence, scheduling, distributed execution, retry timing, and provider execution remain intentionally out of scope for future approved work orders.


## CO-013 Debt Review - 2026-06-28

No new technical debt introduced by CO-013. Persistence, scheduling, distributed execution, retry timing, and provider execution remain intentionally out of scope for future approved work orders.


## WO-014 Debt Review - 2026-06-28

No new technical debt introduced by WO-014. Real provider execution, persistent reservations, scheduling, retry timing, distributed leases, and storage remain intentionally out of scope for future approved work orders.


## WO-015 Review

WO-015 introduced no new technical debt. Future download execution, storage, provider communication, parsing, and persistence remain planned future work and are not debt from this contract phase.


## WO-016 Review

WO-016 introduced no new technical debt. Physical archive writing, checksum calculation, storage lifecycle enforcement, and persistence remain planned future work and are not debt from this metadata-only contract phase.


## BP-003 Baseline Debt Review - 2026-06-28

No new technical debt was introduced by BP-003. Existing carried-forward debt remains open according to its listed planned resolution. Download execution, provider communication, filesystem archive writing, persistence, scheduling, distributed execution, parsing, and database loading remain future phases by design rather than BP-003 defects.

## WO-017 Technical Debt Review

No new technical debt introduced by WO-017. Future real worker execution, worker pools, retry scheduling, provider invocation, archive writing, and persistence remain intentionally out of scope and are not debt for this phase.


## BP-004 Baseline Debt Review - 2026-06-28

No new technical debt was introduced by BP-004. Existing carried-forward debt remains open according to its listed planned resolution. Provider Execution Bridge, real download execution, provider communication, filesystem archive writing, persistence, scheduling, distributed execution, parsing, and database loading remain future phases by design rather than BP-004 defects.


## WO-018 Review

No new technical debt introduced by WO-018. Real provider execution, retries, artifact persistence, and provider-specific adapters remain future scoped work, not debt in this phase.


## TD-BP-005-001 - Execution Bridge exception mapping review

| Field | Value |
|---|---|
| Debt ID | TD-BP-005-001 |
| Description | AO-018 noted that unexpected exception mapping to failed execution results should be reviewed and clarified in a future implementation/correction phase. |
| Introduced In | WO-018 / BP-005 |
| Impact | Non-blocking; may require more precise categorization of unexpected provider-neutral failures. |
| Planned Resolution | Address during Provider Contract Conformance Test Suite or first real provider execution implementation. |
| Status | Open |

## TD-BP-005-002 - Artifact format explicitness

| Field | Value |
|---|---|
| Debt ID | TD-BP-005-002 |
| Description | AO-018 noted that artifact format should be represented explicitly instead of inferred from URI-like artifact references. |
| Introduced In | WO-018 / BP-005 |
| Impact | Non-blocking; future artifact consumers need explicit format semantics. |
| Planned Resolution | Align execution bridge artifact mapping with artifact manifest contracts in a future approved work order. |
| Status | Open |

## TD-BP-005-003 - Logical artifact reference terminology

| Field | Value |
|---|---|
| Debt ID | TD-BP-005-003 |
| Description | AO-018 requested clarification that `artifact.uri` is a logical artifact reference and not a filesystem IO path. |
| Introduced In | WO-018 / BP-005 |
| Impact | Non-blocking documentation clarity issue. |
| Planned Resolution | Keep terminology explicit in future execution bridge and artifact manifest documentation. |
| Status | Open |

## TD-BP-006-001 - Additional `resolve_symbol` failure tests

| Field | Value |
|---|---|
| Debt ID | TD-BP-006-001 |
| Description | AO-019 requested additional failure-path tests for `resolve_symbol` conformance behavior. |
| Introduced In | WO-019 / BP-006 |
| Impact | Non-blocking; current conformance suite covers baseline behavior but can be strengthened for edge cases. |
| Planned Resolution | Add expanded failure-path cases in a future approved conformance hardening work order. |
| Status | Open |

## TD-BP-006-002 - Additional `resolve_timeframe` failure tests

| Field | Value |
|---|---|
| Debt ID | TD-BP-006-002 |
| Description | AO-019 requested additional failure-path tests for `resolve_timeframe` conformance behavior. |
| Introduced In | WO-019 / BP-006 |
| Impact | Non-blocking; current conformance suite covers baseline behavior but can be strengthened for edge cases. |
| Planned Resolution | Add expanded failure-path cases in a future approved conformance hardening work order. |
| Status | Open |

## TD-BP-006-003 - Production adapter conformance clarity

| Field | Value |
|---|---|
| Debt ID | TD-BP-006-003 |
| Description | AO-019 requested explicit documentation that full conformance is required for production adapters, not incomplete skeletons. |
| Introduced In | WO-019 / BP-006 |
| Impact | Non-blocking documentation clarity issue. |
| Planned Resolution | Keep production conformance requirements explicit in provider implementation work orders and release gates. |
| Status | Open |

## TD-WO-020-001 – Dukascopy minimal download is not production complete

| Field | Value |
|---|---|
| Debt ID | TD-WO-020-001 |
| Description | WO-020 supports only a controlled `EURUSD` / `1m` / one-day-or-smaller path with injected transport and metadata-only artifacts. |
| Introduced In | WO-020 |
| Impact | Production Dukascopy workflows still require verified coverage, retries, parsing, archive writing, persistence, and operational safeguards. |
| Planned Resolution | Future approved provider download implementation phases. |
| Status | Open |


## TD-BP-007-001 - Stale Dukascopy WO-010 wording cleanup

| Field | Value |
|---|---|
| Debt ID | TD-BP-007-001 |
| Description | AO-020 noted stale WO-010 wording that should be aligned with WO-020 where it refers to the minimal Dukascopy download capability rather than the original skeleton. |
| Introduced In | WO-020 / BP-007 |
| Impact | Non-blocking documentation clarity issue; implementation behavior is unaffected. |
| Planned Resolution | Update remaining documentation-only wording in a future approved documentation cleanup or provider hardening order without changing functional code. |
| Status | Open |

## TD-BP-007-002 - Dukascopy-specific errors versus base provider exceptions

| Field | Value |
|---|---|
| Debt ID | TD-BP-007-002 |
| Description | AO-020 requested clearer documentation that Dukascopy-specific errors are provider-local details and base provider exceptions remain the standard contract boundary. |
| Introduced In | WO-020 / BP-007 |
| Impact | Non-blocking clarity issue for future provider implementation and audit reviews. |
| Planned Resolution | Standardize provider error documentation in a future approved provider hardening order. |
| Status | Open |

## TD-BP-007-003 - `source_request_url` secret-safety documentation

| Field | Value |
|---|---|
| Debt ID | TD-BP-007-003 |
| Description | AO-020 requested explicit documentation that `source_request_url` must never contain credentials, tokens, API keys, account identifiers, or other secrets. |
| Introduced In | WO-020 / BP-007 |
| Impact | Non-blocking governance/security documentation item; current minimal Dukascopy path does not introduce secrets. |
| Planned Resolution | Enforce and test redaction/secret-safety rules in a future approved provider hardening or security order. |
| Status | Open |


## TD-WO-021-001 – Dukascopy parser is not production complete

| Field | Value |
|---|---|
| Debt ID | TD-WO-021-001 |
| Description | WO-021 implements a controlled structured parser contract only. It does not implement complete Dukascopy binary parsing, CSV/Parquet export, tick parsing, archive integration, semantic candle validation, or database loading. |
| Introduced In | WO-021 |
| Impact | Production Dukascopy ingestion still requires approved future work for full format coverage, semantic validation, archive integration, and persistence. |
| Planned Resolution | Future approved parser hardening, archive, staging, and database-loader work orders. |
| Status | Open |


## TD-BP-008-001 - `metadata.contract_version` requirement decision

| Field | Value |
|---|---|
| Debt ID | TD-BP-008-001 |
| Description | AO-021 requested a future decision on whether `metadata.contract_version` must be explicitly required by the Dukascopy parser contract. |
| Introduced In | WO-021 / BP-008 |
| Impact | Non-blocking contract clarity item; current parser contract remains structurally validated and test-covered. |
| Planned Resolution | Decide and enforce the requirement in a future approved parser hardening or contract clarification work order. |
| Status | Open |

## TD-BP-008-002 - Dukascopy package docstring alignment

| Field | Value |
|---|---|
| Debt ID | TD-BP-008-002 |
| Description | AO-021 requested that the Dukascopy package documentation clearly reflect that a parser contract exists after WO-021. |
| Introduced In | WO-021 / BP-008 |
| Impact | Non-blocking documentation clarity item. |
| Planned Resolution | Keep package-level documentation aligned with parser scope in future documentation-only cleanup. |
| Status | Open |

## TD-BP-008-003 - Semantic OHLC validation deferred

| Field | Value |
|---|---|
| Debt ID | TD-BP-008-003 |
| Description | AO-021 requested explicit documentation that semantic OHLC validation is deferred to a later phase and is not part of the WO-021 structural parser contract. |
| Introduced In | WO-021 / BP-008 |
| Impact | Non-blocking; avoids scope confusion for parser consumers and future auditors. |
| Planned Resolution | Implement semantic candle validation only in a future approved validation/sanitization phase. |
| Status | Open |


## TD-WO-022-001 - Archive writer execution remains future work

| Field | Value |
|---|---|
| Debt ID | TD-WO-022-001 |
| Description | WO-022 creates metadata-only archive write plans but does not implement archive writing, checksum calculation, compression, filesystem/storage adapters, or persistence integration. |
| Introduced In | WO-022 |
| Impact | The pipeline can describe archive intent but cannot yet materialize archive artifacts. |
| Planned Resolution | Implement archive writer execution only in a future approved work order. |
| Status | Open |


## TD-BP-009-001 - Provider-neutral parsed response interface

| Field | Value |
|---|---|
| Debt ID | TD-BP-009-001 |
| Description | AO-022 requested introducing a provider-neutral parsed response interface in a future phase so archive planning does not remain tied to a Dukascopy-specific parser model. |
| Introduced In | WO-022 / BP-009 |
| Impact | Non-blocking architecture evolution item; current implementation is approved for the Dukascopy parser path and remains test-covered. |
| Planned Resolution | Design and implement a provider-neutral parsed response contract in a future approved work order. |
| Status | Open |


## TD-BP-009-002 - ArchiveWritePlanningFailed error category metadata

| Field | Value |
|---|---|
| Debt ID | TD-BP-009-002 |
| Description | AO-022 requested enriching `ArchiveWritePlanningFailed` with explicit error category metadata in a future phase. |
| Introduced In | WO-022 / BP-009 |
| Impact | Non-blocking observability and diagnostics improvement; current event still records planning failure context. |
| Planned Resolution | Add error categorization only in a future approved correction or hardening work order. |
| Status | Open |


## TD-BP-009-003 - Logical references must remain separate from filesystem paths

| Field | Value |
|---|---|
| Debt ID | TD-BP-009-003 |
| Description | AO-022 requested continued governance controls to prevent logical archive references from becoming filesystem paths without explicit implementation phases. |
| Introduced In | WO-022 / BP-009 |
| Impact | Prevents accidental filesystem IO scope creep in metadata-only archive planning layers. |
| Planned Resolution | Maintain explicit separation until an approved archive writer/storage adapter phase defines filesystem or object-storage behavior. |
| Status | Open |


## TD-WO-023-001 - Production archive subsystem remains future work

| Field | Value |
|---|---|
| Debt ID | TD-WO-023-001 |
| Description | WO-023 implements a minimal archive writer only. Production archive lifecycle, checksum calculation, compression, retention, object storage, idempotent overwrite policy, persistence integration, and operational safeguards remain future work. |
| Introduced In | WO-023 |
| Impact | The system can materialize planned artifacts through a storage abstraction for controlled use, but it is not yet a production archive subsystem. |
| Planned Resolution | Implement archive lifecycle, checksum calculation, storage hardening, and persistence integration in future approved work orders. |
| Status | Open |


## TD-BP-010-001 - StorageWriteRequest usage clarity

| Field | Value |
|---|---|
| Debt ID | TD-BP-010-001 |
| Description | AO-023 noted that future work should clarify or use `StorageWriteRequest` inside `RawArchiveWriter` to keep write intent explicit and auditable. |
| Introduced In | WO-023 / BP-010 |
| Impact | Low; current tests pass and behavior is approved, but future writer expansion should avoid ambiguity in storage request construction. |
| Planned Resolution | Address in a dedicated future Work Order before expanding archive writing behavior. |
| Status | Open |

## TD-BP-010-002 - Archive write failure error category metadata

| Field | Value |
|---|---|
| Debt ID | TD-BP-010-002 |
| Description | Add optional `error_category` metadata to archive write failure events in a future phase. |
| Introduced In | WO-023 / BP-010 |
| Impact | Low; improves diagnostics and observability without changing current approved writer behavior. |
| Planned Resolution | Add in a future observability or archive hardening Work Order. |
| Status | Open |

## TD-BP-010-003 - Storage abstraction remains the only IO path

| Field | Value |
|---|---|
| Debt ID | TD-BP-010-003 |
| Description | Future filesystem or object-storage IO must continue to flow only through the approved storage abstraction. Direct IO paths must not be introduced without a separate approved Work Order. |
| Introduced In | WO-023 / BP-010 |
| Impact | Medium; bypassing storage abstraction would weaken auditability and testability. |
| Planned Resolution | Enforce in future archive writer, lifecycle, and storage adapter Work Orders. |
| Status | Open |

## TD-BP-010-004 - LocalFilesystemStorage lifecycle boundary

| Field | Value |
|---|---|
| Debt ID | TD-BP-010-004 |
| Description | `LocalFilesystemStorage` must not be expanded into lifecycle, retention, cleanup, compression, checksum, or archival policy management without a dedicated Work Order. |
| Introduced In | WO-023 / BP-010 |
| Impact | Medium; uncontrolled expansion could blur minimal writer responsibilities. |
| Planned Resolution | Keep lifecycle/retention/compression/checksum work in explicit future phases. |
| Status | Open |


## TD-WO-024-001 - Production archive integrity extensions

| Field | Value |
|---|---|
| Debt ID | TD-WO-024-001 |
| Description | Archive integrity verification currently supports local storage root verification and SHA-256 only. Object storage, persisted manifest verification workflows, lifecycle hooks, and retention integration remain future work. |
| Introduced In | WO-024 |
| Impact | Production archive operations will require additional storage backends and operational controls before broad deployment. |
| Planned Resolution | Future dedicated work order for production archive integrity/lifecycle integration. |
| Status | Open |


## TD-BP-011-001 - Streaming SHA-256 for archive integrity

| Field | Value |
|---|---|
| Debt ID | TD-BP-011-001 |
| Description | AO-024 requested replacing read-all `read_bytes()` hashing with streaming SHA-256 in a future phase. |
| Introduced In | WO-024 / BP-011 |
| Impact | Medium; large artifacts should be verified without loading the entire file into memory. |
| Planned Resolution | Implement streaming checksum verification in a dedicated archive integrity hardening Work Order. |
| Status | Open |

## TD-BP-011-002 - Explicit artifact identity mismatch tests

| Field | Value |
|---|---|
| Debt ID | TD-BP-011-002 |
| Description | AO-024 requested explicit tests for `artifact_id` mismatch and logical reference mismatch. |
| Introduced In | WO-024 / BP-011 |
| Impact | Low; current identity verification exists, but explicit mismatch coverage should be strengthened. |
| Planned Resolution | Add targeted failure-path tests in a future correction or integrity hardening Work Order. |
| Status | Open |

## TD-BP-011-003 - Structured integrity failure error categories

| Field | Value |
|---|---|
| Debt ID | TD-BP-011-003 |
| Description | AO-024 requested a structured `error_category` for archive integrity failures. |
| Introduced In | WO-024 / BP-011 |
| Impact | Low; improves observability and downstream handling of integrity failures. |
| Planned Resolution | Add structured error categories in a future observability or integrity hardening Work Order. |
| Status | Open |

## TD-025 - Database Loader Production Execution Deferred

| Field | Value |
|---|---|
| Debt ID | TD-025 |
| Description | The Database Loader Foundation defines contracts and preparation lifecycle only. Actual PostgreSQL execution, COPY/UPSERT strategy, transaction handling, persistence audit records, and operational retry behavior remain future work. |
| Introduced In | WO-025 |
| Impact | The system can plan and prepare loads but cannot yet load archive data into PostgreSQL. |
| Planned Resolution | Future explicit database loading implementation work order. |
| Status | Open |

## TD-BP-012-001 - DatabaseLoader abstraction decision

| Field | Value |
|---|---|
| Debt ID | TD-BP-012-001 |
| Description | AO-025 requested a future decision on whether `DatabaseLoader` should become truly abstract or remain a concrete preparation boundary. |
| Introduced In | WO-025 / BP-012 |
| Impact | Non-blocking design clarity issue for future database execution phases. |
| Planned Resolution | Resolve before introducing PostgreSQL execution, COPY, UPSERT, or persistence implementation. |
| Status | Open |

## TD-BP-012-002 - Unified logical_reference validator

| Field | Value |
|---|---|
| Debt ID | TD-BP-012-002 |
| Description | AO-025 requested reuse of a unified `logical_reference` validator across archive, integrity, and database loader boundaries. |
| Introduced In | WO-025 / BP-012 |
| Impact | Non-blocking consistency issue; duplicate validation semantics could drift in future phases. |
| Planned Resolution | Introduce shared logical reference validation in a future approved hardening order. |
| Status | Open |

## TD-BP-012-003 - Planning-label clarity

| Field | Value |
|---|---|
| Debt ID | TD-BP-012-003 |
| Description | AO-025 requested that `FUTURE_BULK` and similar labels remain clearly documented as planning labels only, not implemented strategies. |
| Introduced In | WO-025 / BP-012 |
| Impact | Non-blocking documentation clarity issue for future loader execution design. |
| Planned Resolution | Keep planning labels explicit in future database loader implementation work orders. |
| Status | Open |


## TD-WO-026-001 - Real database connection implementation deferred

| Field | Value |
|---|---|
| Debt ID | TD-WO-026-001 |
| Description | WO-026 intentionally introduces a metadata-only session boundary; concrete PostgreSQL connection management remains future work. |
| Introduced In | WO-026 |
| Impact | Future loader execution still cannot connect to PostgreSQL or execute load operations. |
| Planned Resolution | Implement concrete database connection boundary, transaction policy, and loader execution in separately approved future Work Orders. |
| Status | Open |

## TD-WO-026-002 - Transaction and pooling policy deferred

| Field | Value |
|---|---|
| Debt ID | TD-WO-026-002 |
| Description | Transaction management and connection pooling remain excluded from WO-026. |
| Introduced In | WO-026 |
| Impact | Production load execution requires additional operational design before database writes are allowed. |
| Planned Resolution | Define transaction, pooling, and error-handling policies in a future database execution phase. |
| Status | Open |


## TD-BP-013-001 - Protect internal session state from direct mutation

| Field | Value |
|---|---|
| Debt ID | TD-BP-013-001 |
| Description | AO-026 requested future hardening to protect internal session state from direct mutation beyond the current approved boundary. |
| Introduced In | WO-026 / BP-013 |
| Impact | Medium; direct mutation risks lifecycle inconsistency if future implementation exposes mutable internals. |
| Planned Resolution | Harden the session boundary in a future approved correction or implementation phase before concrete DB connections are added. |
| Status | Open |


## TD-BP-013-002 - Secret-like configuration metadata keys must be rejected

| Field | Value |
|---|---|
| Debt ID | TD-BP-013-002 |
| Description | AO-026 requested future prevention of secret-like keys in `configuration_metadata`. |
| Introduced In | WO-026 / BP-013 |
| Impact | Medium; metadata must remain non-secret and audit-safe. |
| Planned Resolution | Add explicit metadata key screening in a future approved database session hardening order. |
| Status | Open |


## TD-BP-013-003 - Configuration metadata must never contain credentials

| Field | Value |
|---|---|
| Debt ID | TD-BP-013-003 |
| Description | AO-026 requested documentation and future enforcement that `configuration_metadata` must never contain credentials. |
| Introduced In | WO-026 / BP-013 |
| Impact | High if violated in future phases; credentials must not be stored in governance-visible or audit metadata. |
| Planned Resolution | Introduce credential-safe configuration handling before concrete PostgreSQL adapters are implemented. |
| Status | Open |


## TD-BP-013-004 - Live database connection objects must stay out of metadata

| Field | Value |
|---|---|
| Debt ID | TD-BP-013-004 |
| Description | AO-026 requested future enforcement that live connection objects are not stored inside session metadata. |
| Introduced In | WO-026 / BP-013 |
| Impact | Medium; storing live objects in metadata would break immutability and auditability. |
| Planned Resolution | Add explicit type/value validation before implementing concrete connection adapters. |
| Status | Open |

| TD-027 | PostgreSQL adapter does not yet define production connection pooling, retry, real optional integration-test environment, or loader execution policy. | WO-027 | Real database operations cannot be used until future approved phases define operational policy. | Define PostgreSQL execution, pooling, transaction, and integration-test strategy in future Work Orders. | Open |


## TD-BP-014-001 - Validate password source indicator is not the actual password

| Field | Value |
|---|---|
| Debt ID | TD-BP-014-001 |
| Description | AO-027 requested a future validation that `password_source_indicator` is not equal to the actual password. |
| Introduced In | WO-027 / BP-014 |
| Impact | Could leak credentials if misused by future configuration code. |
| Planned Resolution | Add secret-safety validation in a future approved database hardening work order. |
| Status | Open |


## TD-BP-014-002 - Password source indicator semantics

| Field | Value |
|---|---|
| Debt ID | TD-BP-014-002 |
| Description | AO-027 requested explicit documentation that `password_source_indicator` is only a source description, not a secret. |
| Introduced In | WO-027 / BP-014 |
| Impact | Non-blocking security/governance clarity item. |
| Planned Resolution | Keep documented and enforce in future configuration validation. |
| Status | Open |


## TD-BP-014-003 - PostgreSQL adapter state transition strictness

| Field | Value |
|---|---|
| Debt ID | TD-BP-014-003 |
| Description | AO-027 requested improved adapter state transition strictness later. |
| Introduced In | WO-027 / BP-014 |
| Impact | Non-blocking lifecycle-hardening item. |
| Planned Resolution | Address in a future approved PostgreSQL connection hardening order. |
| Status | Open |


## TD-BP-014-004 - Prevent bypass of adapter for future SQL execution

| Field | Value |
|---|---|
| Debt ID | TD-BP-014-004 |
| Description | AO-027 requested that future SQL execution continue to go through approved adapter/session boundaries. |
| Introduced In | WO-027 / BP-014 |
| Impact | Future loader implementation could bypass approved safety boundaries if not governed. |
| Planned Resolution | Enforce boundary usage in future database execution/load work orders and tests. |
| Status | Open |

## TD-WO-028-001 - Real database load execution remains future work

| Field | Value |
|---|---|
| Debt ID | TD-WO-028-001 |
| Description | WO-028 coordinates loader/session/adapter lifecycle but deliberately does not execute actual load operations. |
| Introduced In | WO-028 |
| Impact | Validated artifacts cannot yet be inserted into PostgreSQL. |
| Planned Resolution | Implement an approved future database load execution work order with explicit SQL/COPY/UPSERT governance. |
| Status | Open |

## TD-WO-028-002 - Failure categorization for load execution

| Field | Value |
|---|---|
| Debt ID | TD-WO-028-002 |
| Description | WO-028 maps failures into a generic failed execution result without structured failure categories. |
| Introduced In | WO-028 |
| Impact | Future operational debugging may need more granular error reporting. |
| Planned Resolution | Add structured error categories in a future database execution hardening phase. |
| Status | Open |
