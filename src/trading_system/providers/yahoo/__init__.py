"""Yahoo Finance provider adapter skeleton.

WO-012 provides only a concrete skeleton adapter, static capability declaration,
representative mapping infrastructure, and provider-neutral health integration.
It does not implement remote communication, downloads, parsing, database loading,
authentication, caching, or trading logic.
"""

from .adapter import YahooFinanceProvider
from .capabilities import YAHOO_CONTRACT_VERSION, YAHOO_PROVIDER_ID, get_yahoo_capabilities
from .health import skeleton_health_check
from .symbol_mapper import YahooSymbolMapper
from .timeframe_mapper import YahooTimeframeMapper

__all__ = [
    "YAHOO_CONTRACT_VERSION",
    "YAHOO_PROVIDER_ID",
    "YahooFinanceProvider",
    "YahooSymbolMapper",
    "YahooTimeframeMapper",
    "get_yahoo_capabilities",
    "skeleton_health_check",
]
