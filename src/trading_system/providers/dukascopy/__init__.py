"""Dukascopy adapter package.

WO-020 adds a minimal metadata-only historical request path through injected
transport. WO-021 adds a structural response parser contract and immutable
parser models. The package still avoids production bulk downloads, archive
writes, filesystem writes, database loading, provider authentication, semantic
OHLC validation, and trading logic.
"""

from .adapter import DukascopyProvider
from .capabilities import DUKASCOPY_CAPABILITIES, DUKASCOPY_CONTRACT_VERSION, DUKASCOPY_PROVIDER_ID
from .client import DukascopyClient, DukascopyRequest, DukascopyResponse, DukascopyTransport
from .parser import DukascopyResponseParser
from .parser_models import DukascopyPayloadMetadata, DukascopyRawRecord, ParsedDukascopyResponse
from .symbol_mapper import DukascopySymbolMapper
from .timeframe_mapper import DukascopyTimeframeMapper

__all__ = [
    "DUKASCOPY_CAPABILITIES",
    "DUKASCOPY_CONTRACT_VERSION",
    "DUKASCOPY_PROVIDER_ID",
    "DukascopyClient",
    "DukascopyPayloadMetadata",
    "DukascopyProvider",
    "DukascopyRawRecord",
    "DukascopyResponseParser",
    "DukascopyRequest",
    "DukascopyResponse",
    "ParsedDukascopyResponse",
    "DukascopySymbolMapper",
    "DukascopyTimeframeMapper",
    "DukascopyTransport",
]
