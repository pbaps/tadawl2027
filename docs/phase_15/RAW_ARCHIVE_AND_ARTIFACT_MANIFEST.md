# Phase 15 - Raw Archive & Artifact Manifest Manager

## Scope

WO-016 implements only provider-independent metadata objects for future raw archive artifacts. It does not download data, contact providers, create files, create directories, parse data, calculate checksums, or persist manifests.

## Architecture Summary

The artifact layer describes future downloaded artifacts through immutable value objects:

- `ArchiveManifest`: one metadata record for one expected archive artifact.
- `ArchiveLayoutKey`: logical layout inputs such as provider, asset, timeframe, year, month, artifact type, and artifact id.
- `LogicalArchiveLayout`: pure layout descriptor that returns abstract relative logical paths only.
- `ChecksumValue`: algorithm-qualified checksum syntax record.
- `ArtifactManifestValidator`: metadata-only validator for manifest consistency.

## Archive Manifest Contract

Each manifest contains:

- `manifest_id`
- `job_id`
- `provider`
- `artifact_id`
- `artifact_type`
- `logical_path`
- `checksum`
- `checksum_algorithm`
- `created_at`
- `contract_version`
- optional immutable metadata

All manifest timestamps must be timezone-aware UTC.

## Logical Archive Layout

Logical archive paths are abstract identifiers, not OS filesystem paths. The layout uses forward-slash segments such as:

```text
archive/{provider}/{asset_id}/{timeframe}/year={YYYY}/month={MM}/{artifact_type}/{artifact_id}
```

The layout manager validates syntax only. It does not create directories or check existence.

## Checksum Contract

Supported checksum algorithms:

| Algorithm | Status | Syntax |
|---|---|---|
| `sha256` | Preferred | 64 lowercase hexadecimal characters |
| `md5` | Legacy only | 32 lowercase hexadecimal characters |

The checksum layer validates format only. It does not calculate hashes.

## Artifact Validation

Validation covers:

- required manifest fields
- UTC timestamp rules
- checksum syntax
- checksum algorithm consistency
- logical path syntax
- logical path ending with artifact id
- contract version matching

Validation does not inspect files or provider state.

## Explicit Non-Scope

WO-016 does not include:

- filesystem writes
- directory creation
- archive creation
- downloads
- provider runtime calls
- HTTP
- CSV or Parquet parsing
- PostgreSQL
- threading or multiprocessing
- trading logic

## Stability

This manifest metadata contract is **Stable** for future orchestration and execution phases. Physical archive writing and lifecycle enforcement remain future implementation work.
