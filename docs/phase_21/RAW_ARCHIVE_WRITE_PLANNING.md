# Phase 21 – Raw Archive Write Planning Layer

## Scope

WO-022 implements a provider-independent planning layer that converts existing provider artifact metadata, validated parser output, and archive manifests into immutable archive write plans.

This phase plans future archive operations only. It does **not** write files, create directories, create archives, calculate checksums, check filesystem existence, communicate with providers, parse payloads, load PostgreSQL, run concurrency, or implement trading logic.

## Responsibilities

The archive write planning layer is responsible for:

- validating manifest compatibility with provider artifact metadata;
- validating parser metadata compatibility with manifest metadata;
- describing logical archive locations and filenames;
- declaring the planned archive format;
- declaring the planned checksum algorithm;
- preserving planning metadata for auditability;
- emitting immutable planning events.

## Implemented Components

- `ArchiveWritePlan`
- `PlannedArtifact`
- `PlannedArchiveLocation`
- `ArchiveWritePlanner`
- `ArchiveWritePlanningResult`
- `ArchiveWritePlanningError`
- `ArchiveWriteEvent`
- `ArchiveWriteEventType`

## Logical Archive References

Archive write plans use abstract logical references only. These references are not operating-system paths and must not be interpreted as authorization to create directories or files.

A planned location contains:

- `logical_path`
- `logical_filename`
- derived `logical_reference`

The planner validates path syntax using the existing archive layout rules from ADR-024.

## Compatibility Rules

The planner validates that:

- provider artifact ID matches the archive manifest artifact ID;
- provider ID matches the archive manifest provider;
- parser provider matches the archive manifest provider;
- parser metadata provider, symbol, timeframe, and contract version are internally consistent;
- parser contract version matches the manifest contract version;
- manifest metadata constraints such as `provider_symbol` and `timeframe` match parser output when present;
- planned timestamp is timezone-aware UTC;
- checksum algorithm is declared but not calculated.

## Event Contract

The planner emits immutable events only:

- `ArchiveWritePlanned`
- `ArchiveWritePlanningFailed`

There is no event bus implementation.

## Explicit Non-Scope

- filesystem writes;
- directory creation;
- archive creation;
- compression;
- checksum calculation;
- filesystem existence checks;
- PostgreSQL persistence;
- parser implementation changes;
- provider communication;
- feature generation;
- signal generation;
- trading logic.

## Production Limitations

WO-022 intentionally stops before execution. Future approved work is required for the archive writer, checksum calculation, archive lifecycle policy, filesystem/storage adapters, and persistence integration.
