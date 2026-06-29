"""WO-020 tests for minimal Dukascopy historical request path."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from trading_system.providers.base import ArtifactKind, DateTimeRange, HistoricalDownloadRequest
from trading_system.providers.base.exceptions import ConnectionError, DataFormatError, ProviderUnavailableError
from trading_system.providers.dukascopy import DukascopyClient, DukascopyProvider, DukascopyRequest, DukascopyResponse
from trading_system.providers.dukascopy.errors import DukascopyUnsupportedSymbolError, DukascopyUnsupportedTimeframeError

PROJECT_ROOT = Path(__file__).resolve().parents[2]
START = datetime(2026, 1, 1, tzinfo=UTC)
END = START + timedelta(hours=1)


class MockTransport:
    """Transport double that records requests and never contacts a real provider."""

    def __init__(self, *, response: DukascopyResponse | None = None, exc: Exception | None = None) -> None:
        self.response = response or DukascopyResponse(status_code=200, content=b"mock-binary-payload")
        self.exc = exc
        self.sent_requests: list[DukascopyRequest] = []

    def send(self, request: DukascopyRequest) -> DukascopyResponse:
        self.sent_requests.append(request)
        if self.exc is not None:
            raise self.exc
        return self.response


def make_history_request(
    *,
    provider_symbol: str = "EURUSD",
    timeframe: str = "1m",
    start: datetime = START,
    end: datetime = END,
) -> HistoricalDownloadRequest:
    return HistoricalDownloadRequest(
        asset_id="EUR_USD",
        canonical_symbol="EUR/USD",
        provider_symbol=provider_symbol,
        timeframe=timeframe,
        time_range=DateTimeRange(start=start, end=end),
        contract_version="market-data-contract-v1.0",
    )


def test_request_construction_uses_injected_client_metadata_only() -> None:
    transport = MockTransport()
    client = DukascopyClient(transport=transport)

    request = client.build_history_request(
        provider_symbol="EURUSD",
        timeframe="1m",
        start_time=START,
        end_time=END,
        metadata={"contract_version": "market-data-contract-v1.0"},
    )

    assert request.method == "GET"
    assert request.provider_symbol == "EURUSD"
    assert request.timeframe == "1m"
    assert "symbol=EURUSD" in request.url
    assert "timeframe=1m" in request.url
    assert request.headers["Accept"] == "application/octet-stream"
    assert transport.sent_requests == []


def test_supported_minimal_path_returns_provider_artifact_metadata() -> None:
    transport = MockTransport(response=DukascopyResponse(status_code=200, content=b"abc"))
    provider = DukascopyProvider(client=DukascopyClient(transport=transport))

    artifact = provider.download_history(make_history_request())

    assert artifact.provider_id == "dukascopy"
    assert artifact.kind is ArtifactKind.RAW_CANDLE_HISTORY
    assert artifact.uri.startswith("dukascopy://raw/EURUSD/1m/")
    assert artifact.checksum is None
    assert artifact.created_at is not None
    assert artifact.metadata["artifact_format"] == "binary"
    assert artifact.metadata["artifact_category"] == "minimal_historical_response"
    assert artifact.metadata["content_length"] == 3
    assert len(transport.sent_requests) == 1


def test_unsupported_symbol_is_rejected_before_transport_send() -> None:
    transport = MockTransport()
    provider = DukascopyProvider(client=DukascopyClient(transport=transport))

    with pytest.raises(DukascopyUnsupportedSymbolError):
        provider.download_history(make_history_request(provider_symbol="GBPUSD"))

    assert transport.sent_requests == []


def test_unsupported_timeframe_is_rejected_before_transport_send() -> None:
    transport = MockTransport()
    provider = DukascopyProvider(client=DukascopyClient(transport=transport))

    with pytest.raises(DukascopyUnsupportedTimeframeError):
        provider.download_history(make_history_request(timeframe="5m"))

    assert transport.sent_requests == []


def test_date_range_is_limited_for_minimal_path() -> None:
    transport = MockTransport()
    provider = DukascopyProvider(client=DukascopyClient(transport=transport))

    with pytest.raises(DukascopyUnsupportedTimeframeError):
        provider.download_history(make_history_request(end=START + timedelta(days=2)))

    assert transport.sent_requests == []


def test_transport_failure_maps_to_provider_exception() -> None:
    transport = MockTransport(exc=RuntimeError("offline"))
    provider = DukascopyProvider(client=DukascopyClient(transport=transport))

    with pytest.raises(ConnectionError):
        provider.download_history(make_history_request())


def test_provider_unavailable_response_maps_to_provider_exception() -> None:
    transport = MockTransport(response=DukascopyResponse(status_code=503, content=b""))
    provider = DukascopyProvider(client=DukascopyClient(transport=transport))

    with pytest.raises(ProviderUnavailableError):
        provider.download_history(make_history_request())


def test_unexpected_response_maps_to_provider_exception() -> None:
    transport = MockTransport(response=DukascopyResponse(status_code=500, content=b""))
    provider = DukascopyProvider(client=DukascopyClient(transport=transport))

    with pytest.raises(DataFormatError):
        provider.download_history(make_history_request())


def test_no_real_network_client_libraries_or_forbidden_runtime_tokens() -> None:
    forbidden_tokens = {
        "import requests",
        "from requests",
        "import httpx",
        "from httpx",
        "import aiohttp",
        "from aiohttp",
        "urllib.request",
        "socket",
        "pandas.read_csv",
        "pyarrow",
        "parquet",
        "sqlalchemy.create_engine",
        "psycopg",
        "open(",
        ".write(",
        "COPY ",
        "UPSERT",
        "MetaTrader5",
        "yfinance",
    }
    for path in (PROJECT_ROOT / "src" / "trading_system" / "providers" / "dukascopy").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        for token in forbidden_tokens:
            assert token not in text, f"Forbidden token {token!r} found in {path}"
