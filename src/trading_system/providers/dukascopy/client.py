"""Minimal Dukascopy client abstraction for WO-020.

This module builds request metadata and delegates transport to an injected
object. It never imports a concrete network library and never performs global
network calls by itself.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType
from typing import Any, Mapping, Protocol
from urllib.parse import urlencode

from trading_system.providers.base.exceptions import ConnectionError, DataFormatError, ProviderUnavailableError

DUKASCOPY_BASE_URL = "https://datafeed.dukascopy.com/datafeed"


def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


@dataclass(frozen=True, slots=True)
class DukascopyRequest:
    """Provider request metadata for a minimal historical history call."""

    method: str
    url: str
    provider_symbol: str
    timeframe: str
    start_time: datetime
    end_time: datetime
    headers: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.method != "GET":
            raise ValueError("DukascopyRequest.method must be GET")
        if not self.url.startswith(DUKASCOPY_BASE_URL):
            raise ValueError("DukascopyRequest.url must use the approved Dukascopy base URL")
        _require_utc(self.start_time, "start_time")
        _require_utc(self.end_time, "end_time")
        if self.start_time >= self.end_time:
            raise ValueError("start_time must be earlier than end_time")
        object.__setattr__(self, "headers", MappingProxyType(dict(self.headers)))


@dataclass(frozen=True, slots=True)
class DukascopyResponse:
    """Transport response metadata returned by an injected test transport."""

    status_code: int
    content: bytes
    headers: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "headers", MappingProxyType(dict(self.headers)))


class DukascopyTransport(Protocol):
    """Injected transport protocol used to avoid hard-coded network clients."""

    def send(self, request: DukascopyRequest) -> DukascopyResponse:
        """Return response metadata for a request."""


class DukascopyClient:
    """Minimal request/response client with injected transport only."""

    def __init__(self, *, transport: DukascopyTransport, base_url: str = DUKASCOPY_BASE_URL) -> None:
        if not base_url.startswith("https://"):
            raise ValueError("Dukascopy client base_url must be https")
        self._transport = transport
        self._base_url = base_url.rstrip("/")

    @property
    def base_url(self) -> str:
        """Return configured base URL."""

        return self._base_url

    def build_history_request(
        self,
        *,
        provider_symbol: str,
        timeframe: str,
        start_time: datetime,
        end_time: datetime,
        metadata: Mapping[str, Any] | None = None,
    ) -> DukascopyRequest:
        """Build a minimal Dukascopy history request without sending it."""

        _require_utc(start_time, "start_time")
        _require_utc(end_time, "end_time")
        if start_time >= end_time:
            raise ValueError("start_time must be earlier than end_time")
        if not provider_symbol:
            raise ValueError("provider_symbol is required")
        if not timeframe:
            raise ValueError("timeframe is required")
        query = urlencode(
            {
                "symbol": provider_symbol,
                "timeframe": timeframe,
                "start": start_time.isoformat(),
                "end": end_time.isoformat(),
                "contract": (metadata or {}).get("contract_version", "market-data-contract-v1.0"),
            }
        )
        url = f"{self._base_url}/history?{query}"
        return DukascopyRequest(
            method="GET",
            url=url,
            provider_symbol=provider_symbol,
            timeframe=timeframe,
            start_time=start_time,
            end_time=end_time,
            headers={"Accept": "application/octet-stream"},
        )

    def send_history_request(self, request: DukascopyRequest) -> DukascopyResponse:
        """Send through the injected transport and normalize transport failures."""

        try:
            response = self._transport.send(request)
        except ProviderUnavailableError:
            raise
        except Exception as exc:  # transport adapters are normalized at this boundary
            raise ConnectionError("Dukascopy transport failure") from exc
        if response.status_code in {502, 503, 504}:
            raise ProviderUnavailableError("Dukascopy provider unavailable")
        if response.status_code < 200 or response.status_code >= 300:
            raise DataFormatError(f"Unexpected Dukascopy response status: {response.status_code}")
        if not isinstance(response.content, bytes):
            raise DataFormatError("Dukascopy response content must be bytes")
        return response
