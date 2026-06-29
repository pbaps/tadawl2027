# Phase 23 - Archive Integrity Verification

## Scope

WO-024 implements provider-independent integrity verification for artifacts that have already been written through the approved raw archive writer. The verifier confirms that an archived artifact matches the approved write result and archive manifest.

This phase does not implement database loading, bulk ingestion, compression, retention, lifecycle management, provider communication, HTTP, threading, multiprocessing, or trading logic.

## Components

### `archive_integrity.py`

Defines `ArchiveIntegrityVerifier`, which accepts:

- `ArchiveWriteResult`
- `ArchiveManifest`

The verifier resolves the logical artifact reference under a configured local storage root, reads the written artifact, calculates SHA-256, validates the file size, validates logical artifact identity, and returns an immutable verification outcome.

### `integrity_models.py`

Defines immutable integrity result models:

- checksum value
- checksum algorithm
- file size
- expected file size
- verification timestamp
- integrity status

Supported statuses:

- `passed`
- `failed`
- `missing`

### `integrity_events.py`

Defines immutable events:

- `ArchiveIntegrityStarted`
- `ArchiveIntegrityPassed`
- `ArchiveIntegrityFailed`

No event bus is introduced.

## Validation Rules

The verifier validates:

- artifact id consistency
- job id consistency
- logical archive reference consistency
- SHA-256 checksum match
- file size match
- missing artifact state
- UTC verification timestamps

## Boundaries

WO-024 reads an existing artifact only to verify integrity. It does not create archives, alter archives, write files, update manifests, load PostgreSQL, execute providers, parse market data, or run a bulk pipeline.

## Assumptions

- `ArchiveManifest.logical_path` is the canonical logical artifact reference for the written artifact.
- WO-024 supports SHA-256 verification as the production-preferred checksum algorithm.
- MD5 remains a manifest syntax option for legacy metadata, but WO-024 verification is intentionally SHA-256-only.

## Risks

- Object storage verification is not implemented yet.
- Manifest persistence is not implemented yet.
- Lifecycle and retention enforcement remain future work.
