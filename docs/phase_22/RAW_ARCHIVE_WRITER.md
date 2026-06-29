# Phase 22 – Raw Archive Writer Minimal Implementation

## Status

Implemented by WO-023. Pending Project Manager review.

## Objective

WO-023 introduces the first minimal archive writer capable of materializing an approved `ArchiveWritePlan` through an injected storage abstraction.

This is not a production archive subsystem. It intentionally excludes checksum calculation, compression, retention, lifecycle management, PostgreSQL loading, bulk execution, retry engines, concurrency, and trading logic.

## Components

### Storage Abstraction

`src/trading_system/download/storage.py` defines the provider-independent storage boundary:

- `write_bytes(logical_reference, payload, overwrite=False)`
- `exists(logical_reference)`
- `create_directory(logical_directory)`

A minimal `LocalFilesystemStorage` implementation maps validated logical archive references under a configured root. It is suitable for tests and local contract verification only.

### Storage Models

`src/trading_system/download/storage_models.py` defines immutable storage records:

- `StorageWriteRequest`
- `StorageWriteReceipt`
- `StorageWriteStatus`

All timestamp fields must be timezone-aware UTC.

### Archive Writer

`src/trading_system/download/archive_writer.py` defines:

- `RawArchiveWriter`
- `ArchiveWriteResult`
- `ArchiveWriterResult`
- `ArchiveWriterEvent`
- `ArchiveWriterEventType`

The writer accepts an `ArchiveWritePlan` and a byte payload, creates the required logical directory through storage, writes the payload through storage, and returns immutable result metadata.

## Overwrite Policy

Default behavior is conservative:

- if the target logical reference already exists, the write fails;
- overwrite is allowed only when `RawArchiveWriter(overwrite_existing=True)` is explicitly configured.

## Logical References

Logical references remain validated abstract archive references. The storage implementation is responsible for mapping those references under its configured root. Logical references must not include absolute paths, drive prefixes, URI schemes, backslashes, or traversal segments.

## Explicitly Excluded

- checksum calculation
- compression
- retention
- archive lifecycle
- archive cleanup
- PostgreSQL loading
- bulk pipeline execution
- retry engine
- threading or multiprocessing
- trading logic
