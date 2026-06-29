"""Dukascopy parser errors mapped to the provider SDK hierarchy."""

from __future__ import annotations

from trading_system.providers.base.exceptions import DataFormatError


class DukascopyParserError(DataFormatError):
    """Base class for Dukascopy parser contract failures."""


class InvalidDukascopyPayloadError(DukascopyParserError):
    """Payload is not a supported structured Dukascopy parser input."""


class UnsupportedDukascopyFormatError(DukascopyParserError):
    """Payload declares a response format outside this parser contract."""


class MissingDukascopyFieldError(DukascopyParserError):
    """Payload or record is missing a required structural field."""


class MalformedDukascopyResponseError(DukascopyParserError):
    """Payload cannot be decoded or contains malformed structural values."""
