"""MetaTrader 5 adapter skeleton package.

WO-011 implements only a provider-contract-conforming skeleton. It does not
import the MT5 terminal package or implement terminal communication, downloads, parsing,
storage, authentication, or trading logic.
"""

from .adapter import MT5Provider
from .capabilities import MT5_CAPABILITIES, MT5_CONTRACT_VERSION, MT5_PROVIDER_ID
from .symbol_mapper import MT5SymbolMapper
from .timeframe_mapper import MT5TimeframeMapper

__all__ = [
    "MT5_CAPABILITIES",
    "MT5_CONTRACT_VERSION",
    "MT5_PROVIDER_ID",
    "MT5Provider",
    "MT5SymbolMapper",
    "MT5TimeframeMapper",
]
