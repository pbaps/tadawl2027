"""Dukascopy-specific error aliases mapped to provider SDK exceptions."""

from __future__ import annotations

from trading_system.providers.base.exceptions import (
    ConnectionError,
    DataFormatError,
    ProviderUnavailableError,
    UnsupportedAssetError,
    UnsupportedTimeframeError,
)


class DukascopyUnsupportedSymbolError(UnsupportedAssetError):
    """Requested symbol is outside the minimal supported Dukascopy path."""


class DukascopyUnsupportedTimeframeError(UnsupportedTimeframeError):
    """Requested timeframe is outside the minimal supported Dukascopy path."""


class DukascopyTransportError(ConnectionError):
    """Injected transport failed before returning response metadata."""


class DukascopyUnavailableError(ProviderUnavailableError):
    """Provider service was unavailable according to response metadata."""


class DukascopyUnexpectedResponseError(DataFormatError):
    """Response metadata did not match the minimal expected shape."""
