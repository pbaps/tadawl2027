# Phase 10 / WO-011 - MetaTrader 5 Adapter Skeleton

## Status

Implemented as a provider skeleton only.

## Scope

WO-011 introduces a concrete `MT5Provider` class that inherits from the shared Provider SDK Foundation. The adapter validates that the provider interface architecture can support MetaTrader 5 without adding MT5-specific behavior to the shared SDK.

## Implemented Components

- `src/trading_system/providers/mt5/__init__.py`
- `src/trading_system/providers/mt5/adapter.py`
- `src/trading_system/providers/mt5/capabilities.py`
- `src/trading_system/providers/mt5/symbol_mapper.py`
- `src/trading_system/providers/mt5/timeframe_mapper.py`
- `src/trading_system/providers/mt5/health.py`

## Adapter Responsibilities

The skeleton adapter implements the complete `BaseProvider` interface:

- `initialize`
- `shutdown`
- `health_check`
- `get_capabilities`
- `resolve_symbol`
- `resolve_timeframe`
- `download_history`
- `download_ticks`
- `fetch_metadata`

The lifecycle methods only update local skeleton state. They do not allocate terminals, authenticate, open sockets, or communicate with MT5.

## Not Implemented

The following methods intentionally raise `NotImplementedError`:

- `download_history`
- `download_ticks`
- `fetch_metadata`

These methods require terminal communication and remain future work.

## Static Capabilities

The MT5 capability declaration is static and architectural. It is not verified online or by terminal inspection.

Declared capability examples include:

- historical candles
- tick data
- minute/daily/weekly/monthly history
- bid/ask prices
- spread
- tick volume
- real volume
- symbol search
- trading calendar

## Symbol Mapping

The symbol mapper provides representative examples only. MT5 symbols are broker dependent, and a complete broker symbol table is out of scope for WO-011.

Representative mappings include:

- `EUR/USD` -> `EURUSD`
- `GBP/USD` -> `GBPUSD`
- `USD/JPY` -> `USDJPY`
- `XAU/USD` -> `XAUUSD`
- `US500` -> `US500`

Unknown symbols return `unmapped` instead of guessing.

## Timeframe Mapping

The timeframe mapper provides representative mapping definitions only:

- `1m` -> `TIMEFRAME_M1`
- `5m` -> `TIMEFRAME_M5`
- `15m` -> `TIMEFRAME_M15`
- `1h` -> `TIMEFRAME_H1`
- `4h` -> `TIMEFRAME_H4`
- `1d` -> `TIMEFRAME_D1`
- `1w` -> `TIMEFRAME_W1`
- `1mo` -> `TIMEFRAME_MN1`

Tick requests are handled by the tick download contract rather than candle timeframe mapping.

## Health

The health integration returns a provider-neutral degraded skeleton result. No terminal health check is performed.

## Forbidden Behaviors Preserved

WO-011 does not add:

- `MetaTrader5` import
- terminal communication
- `MetaTrader5.initialize()`
- `MetaTrader5.login()`
- `MetaTrader5.shutdown()`
- history downloads
- tick downloads
- HTTP communication
- database loading
- CSV parsing
- Parquet parsing
- trading logic

## Validation

The full test suite validates inheritance, interface completeness, capability declaration, mapping behavior, unimplemented terminal methods, and absence of forbidden imports or runtime behavior.
