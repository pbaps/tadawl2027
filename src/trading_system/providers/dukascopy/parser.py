"""Dukascopy response parser contract.

The parser validates structured raw response payloads and normalizes them into
immutable internal models. It does not persist, archive, enrich, aggregate, or
calculate market data.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from typing import Any, Mapping

from .capabilities import DUKASCOPY_PROVIDER_ID
from .parser_errors import (
    InvalidDukascopyPayloadError,
    MalformedDukascopyResponseError,
    MissingDukascopyFieldError,
    UnsupportedDukascopyFormatError,
)
from .parser_models import DukascopyPayloadMetadata, DukascopyRawRecord, ParsedDukascopyResponse

SUPPORTED_RESPONSE_FORMAT = "dukascopy_minimal_json_v1"
REQUIRED_PAYLOAD_FIELDS = frozenset({"format", "provider", "symbol", "timeframe", "metadata", "records"})
REQUIRED_RECORD_FIELDS = frozenset({"timestamp_utc", "open", "high", "low", "close"})
_SECRET_QUERY_MARKERS = ("token=", "api_key=", "apikey=", "password=", "secret=")


class DukascopyResponseParser:
    """Validate and normalize structured Dukascopy raw response payloads."""

    provider_id = DUKASCOPY_PROVIDER_ID
    supported_format = SUPPORTED_RESPONSE_FORMAT

    def parse(self, payload: Mapping[str, Any] | bytes | bytearray) -> ParsedDukascopyResponse:
        """Parse a raw structured payload into immutable parser models."""

        decoded = self._decode_payload(payload)
        self._validate_required_fields(decoded, REQUIRED_PAYLOAD_FIELDS, "payload")
        response_format = decoded["format"]
        if response_format != self.supported_format:
            raise UnsupportedDukascopyFormatError(f"Unsupported Dukascopy response format: {response_format}")
        if decoded["provider"] != self.provider_id:
            raise InvalidDukascopyPayloadError("Payload provider must be dukascopy")
        metadata = self._parse_metadata(decoded)
        records = self._parse_records(decoded["records"])
        if metadata.record_count is not None and metadata.record_count != len(records):
            raise MalformedDukascopyResponseError("metadata.record_count does not match raw record count")
        return ParsedDukascopyResponse(
            provider=decoded["provider"],
            symbol=decoded["symbol"],
            timeframe=decoded["timeframe"],
            payload_metadata=metadata,
            raw_records=records,
            parsed_at=datetime.now(UTC),
        )

    @staticmethod
    def _decode_payload(payload: Mapping[str, Any] | bytes | bytearray) -> Mapping[str, Any]:
        if isinstance(payload, Mapping):
            return payload
        if isinstance(payload, (bytes, bytearray)):
            try:
                decoded = json.loads(bytes(payload).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise MalformedDukascopyResponseError("Payload bytes must contain valid UTF-8 JSON") from exc
            if not isinstance(decoded, Mapping):
                raise InvalidDukascopyPayloadError("Decoded payload must be a mapping")
            return decoded
        raise InvalidDukascopyPayloadError("Payload must be a mapping or UTF-8 JSON bytes")

    @staticmethod
    def _validate_required_fields(value: Mapping[str, Any], required_fields: frozenset[str], scope: str) -> None:
        missing = sorted(required_fields.difference(value.keys()))
        if missing:
            raise MissingDukascopyFieldError(f"Missing required {scope} field(s): {', '.join(missing)}")

    @staticmethod
    def _parse_timestamp(value: Any, field_name: str) -> datetime:
        if not isinstance(value, str):
            raise MalformedDukascopyResponseError(f"{field_name} must be an ISO-8601 string")
        normalized = value.replace("Z", "+00:00")
        try:
            timestamp = datetime.fromisoformat(normalized)
        except ValueError as exc:
            raise MalformedDukascopyResponseError(f"{field_name} must be valid ISO-8601") from exc
        offset = timestamp.utcoffset()
        if timestamp.tzinfo is None or offset is None:
            raise MalformedDukascopyResponseError(f"{field_name} must include timezone information")
        return timestamp.astimezone(UTC)

    def _parse_metadata(self, payload: Mapping[str, Any]) -> DukascopyPayloadMetadata:
        raw_metadata = payload["metadata"]
        if not isinstance(raw_metadata, Mapping):
            raise MalformedDukascopyResponseError("metadata must be a mapping")
        source_request_url = raw_metadata.get("source_request_url")
        if source_request_url is not None:
            if not isinstance(source_request_url, str):
                raise MalformedDukascopyResponseError("metadata.source_request_url must be a string when present")
            lowered = source_request_url.lower()
            if any(marker in lowered for marker in _SECRET_QUERY_MARKERS):
                raise MalformedDukascopyResponseError("metadata.source_request_url must not contain secrets")
        record_count = raw_metadata.get("record_count")
        if record_count is not None and not isinstance(record_count, int):
            raise MalformedDukascopyResponseError("metadata.record_count must be an integer when present")
        received_at = raw_metadata.get("received_at")
        parsed_received_at = self._parse_timestamp(received_at, "metadata.received_at") if received_at else None
        known = {"source_request_url", "content_type", "record_count", "received_at", "contract_version"}
        extra = {key: value for key, value in raw_metadata.items() if key not in known}
        return DukascopyPayloadMetadata(
            provider=payload["provider"],
            symbol=payload["symbol"],
            timeframe=payload["timeframe"],
            response_format=payload["format"],
            contract_version=str(raw_metadata.get("contract_version", "market-data-contract-v1.0")),
            source_request_url=source_request_url,
            content_type=raw_metadata.get("content_type"),
            record_count=record_count,
            received_at=parsed_received_at,
            extra=extra,
        )

    def _parse_records(self, records: Any) -> tuple[DukascopyRawRecord, ...]:
        if not isinstance(records, list):
            raise MalformedDukascopyResponseError("records must be a list")
        parsed_records: list[DukascopyRawRecord] = []
        previous_timestamp: datetime | None = None
        for index, record in enumerate(records):
            if not isinstance(record, Mapping):
                raise MalformedDukascopyResponseError(f"records[{index}] must be a mapping")
            self._validate_required_fields(record, REQUIRED_RECORD_FIELDS, f"records[{index}]")
            timestamp = self._parse_timestamp(record["timestamp_utc"], f"records[{index}].timestamp_utc")
            if previous_timestamp is not None and timestamp < previous_timestamp:
                raise MalformedDukascopyResponseError("records must be sorted by timestamp_utc")
            previous_timestamp = timestamp
            fields = {key: value for key, value in record.items() if key != "timestamp_utc"}
            parsed_records.append(DukascopyRawRecord(timestamp_utc=timestamp, fields=fields))
        return tuple(parsed_records)
