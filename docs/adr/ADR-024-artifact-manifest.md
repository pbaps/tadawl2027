# ADR-024 - Artifact Manifest Metadata Contract

## Status

Accepted for WO-016 implementation review.

## Context

The historical download pipeline now has job lifecycle management, orchestration, and execution contract objects. Before actual download execution or storage is introduced, the project needs a provider-independent artifact manifest layer to describe future raw archive outputs in a reproducible and auditable way.

This layer must remain metadata-only so that future storage implementations can be introduced without coupling providers, orchestrators, validators, or database loaders to local filesystem behavior.

## Decision

Define immutable artifact manifest and checksum value objects under `trading_system.download`:

- `ArchiveManifest`
- `ArchiveArtifactType`
- `ArchiveLayoutKey`
- `LogicalArchiveLayout`
- `ChecksumAlgorithm`
- `ChecksumValue`
- `ArtifactManifestValidator`

The manifest contract records logical archive paths, checksum syntax, artifact identity, provider identity, job identity, UTC creation time, and contract version. Logical paths are abstract relative identifiers and must not be treated as OS filesystem paths.

Checksum validation is syntax-only. SHA-256 is the preferred algorithm. MD5 is supported only for legacy metadata compatibility.

## Consequences

Future download execution can return artifact metadata consistently without creating or inspecting files in the contract layer.

Future archive writers can consume manifest records while remaining isolated from provider adapters and orchestration logic.

Tests can prove manifest immutability, timestamp enforcement, checksum syntax, logical path syntax, and absence of forbidden side effects without provider runtime or storage.

## Stability

Stable

The manifest metadata shape is stable for upcoming phases. Physical archive storage policy and lifecycle enforcement remain future implementation work.
