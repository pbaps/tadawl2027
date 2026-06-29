# ADR-011 – Raw Archive and Staging File Separation

## Status

Accepted for WO-006 Project Manager review.

## Context

The project requires reproducible historical data processing. Raw provider outputs must remain recoverable and auditable, while validated/sanitized data requires an efficient staging format before future database loading.

## Decision

The pipeline architecture separates immutable raw archive files from processed/staging files. CSV or provider-native exports are archived as immutable raw artifacts with manifests and checksums. Parquet is the preferred future staging format for validated and sanitized intermediate data, with lineage back to raw manifests.

## Consequences

- Raw provider evidence remains preserved for debugging and reprocessing.
- Staging data can be regenerated from raw archive artifacts and transformation metadata.
- Storage usage increases because raw and staging layers coexist.
- Future implementation must define operational storage roots and lifecycle enforcement.

## Stability

Stable
