# Phase 19 – Dukascopy Minimal Historical Download

## Scope

WO-020 adds the first controlled provider execution capability for the Dukascopy adapter.

The implementation is intentionally minimal and not a production downloader.

## Implemented Boundary

The Dukascopy adapter now supports one metadata-only historical request path:

- provider: `dukascopy`
- provider symbol: `EURUSD`
- timeframe: `1m`
- maximum request span: one day
- transport: injected `DukascopyClient` transport only

## Explicit Non-Scope

The implementation does not include:

- bulk downloads
- retry engine
- production session management
- provider authentication
- CSV parsing
- binary parsing
- tick parsing
- archive writing
- database loading
- threading or multiprocessing
- trading logic

## Client Abstraction

`DukascopyClient` builds request metadata and delegates execution to an injected transport implementing `send(request)`.

The module does not import concrete network client libraries. Tests use mocked transport objects only.

## Artifact Metadata

Successful minimal responses return `ProviderArtifact` metadata only:

- provider id
- provider symbol
- timeframe
- logical `dukascopy://` artifact reference
- artifact format metadata
- response content length metadata
- checksum status `not_available`

No file is created and no archive path is written.

## Error Handling

Failures are normalized into provider SDK exceptions:

- unsupported symbol -> `DukascopyUnsupportedSymbolError`
- unsupported timeframe/range -> `DukascopyUnsupportedTimeframeError`
- transport failure -> provider `ConnectionError`
- unavailable response -> `ProviderUnavailableError`
- unexpected status/content shape -> `DataFormatError`

## Governance Notes

This phase validates that the Provider SDK, Execution Contract, and Execution Bridge can support real provider execution boundaries while preserving provider isolation and testability.
