"""Provider-neutral bridge between execution requests and provider adapters.

The bridge invokes the abstract provider contract only. It does not implement
provider-specific behavior, real downloads, HTTP, filesystem IO, archive writes,
CSV/Parquet parsing, PostgreSQL loading, threading, multiprocessing, or trading
logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Any, Mapping

from trading_system.providers.base.exceptions import (
    AuthenticationError,
    ChecksumMismatch,
    ConnectionError,
    DataFormatError,
    PermanentFailure,
    ProviderError,
    ProviderUnavailableError,
    RateLimitError,
    RetryClass,
    TemporaryFailure,
    UnsupportedAssetError,
    UnsupportedTimeframeError,
)
from trading_system.providers.base.provider import BaseProvider
from trading_system.providers.base.types import ArtifactKind, DateTimeRange, HistoricalDownloadRequest, ProviderArtifact

from .execution_bridge_events import (
    BridgeEvent,
    bridge_execution_completed,
    bridge_execution_failed,
    bridge_execution_started,
    provider_not_implemented,
)
from .execution_contract import DownloadArtifactFormat, DownloadArtifactMetadata, DownloadArtifactType, DownloadExecutionRequest, DownloadExecutionResult
from .execution_errors import DownloadExecutionError, ProviderErrorCategory
from .execution_status import DownloadExecutionStatus


def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


_PROVIDER_ERROR_CATEGORY_BY_TYPE: tuple[tuple[type[BaseException], ProviderErrorCategory], ...] = (
    (AuthenticationError, ProviderErrorCategory.AUTHENTICATION),
    (ConnectionError, ProviderErrorCategory.CONNECTION),
    (ProviderUnavailableError, ProviderErrorCategory.PROVIDER_UNAVAILABLE),
    (RateLimitError, ProviderErrorCategory.RATE_LIMIT),
    (UnsupportedAssetError, ProviderErrorCategory.UNSUPPORTED_ASSET),
    (UnsupportedTimeframeError, ProviderErrorCategory.UNSUPPORTED_TIMEFRAME),
    (TemporaryFailure, ProviderErrorCategory.TEMPORARY_FAILURE),
    (PermanentFailure, ProviderErrorCategory.PERMANENT_FAILURE),
    (DataFormatError, ProviderErrorCategory.DATA_FORMAT),
    (ChecksumMismatch, ProviderErrorCategory.CHECKSUM_MISMATCH),
)


def _provider_error_category(error: BaseException) -> ProviderErrorCategory:
    for error_type, category in _PROVIDER_ERROR_CATEGORY_BY_TYPE:
        if isinstance(error, error_type):
            return category
    return ProviderErrorCategory.UNKNOWN


def _is_retryable(error: BaseException) -> bool:
    if isinstance(error, ProviderError):
        return error.retry_class in {RetryClass.TEMPORARY, RetryClass.RATE_LIMITED, RetryClass.UNKNOWN}
    return False


def _artifact_type(kind: ArtifactKind) -> DownloadArtifactType:
    if kind is ArtifactKind.RAW_TICK_HISTORY:
        return DownloadArtifactType.RAW_TICKS
    if kind is ArtifactKind.METADATA:
        return DownloadArtifactType.PROVIDER_METADATA
    return DownloadArtifactType.RAW_CANDLES


def _artifact_format(uri: str) -> DownloadArtifactFormat:
    lower_uri = uri.lower()
    if lower_uri.endswith(".parquet"):
        return DownloadArtifactFormat.PARQUET
    if lower_uri.endswith(".json"):
        return DownloadArtifactFormat.JSON
    if lower_uri.endswith(".txt"):
        return DownloadArtifactFormat.TEXT
    if lower_uri.endswith(".bin"):
        return DownloadArtifactFormat.BINARY
    return DownloadArtifactFormat.CSV


@dataclass(slots=True)
class ProviderExecutionBridge:
    """Provider-neutral bridge that calls BaseProvider contract methods."""

    events: list[BridgeEvent] = field(default_factory=list)

    def execute_history(
        self,
        request: DownloadExecutionRequest,
        provider: BaseProvider,
        *,
        started_at: datetime | None = None,
        completed_at: datetime | None = None,
        metadata: Mapping[str, Any] | None = None,
    ) -> DownloadExecutionResult:
        """Execute a historical request through the provider interface.

        The provider decides whether the method is implemented. Skeleton
        providers are expected to raise NotImplementedError until future phases.
        """

        if provider.provider_id != request.provider:
            raise ValueError("provider.provider_id must match request.provider")
        started = started_at or datetime.now(UTC)
        _require_utc(started, "started_at")
        self.events.append(bridge_execution_started(request.job_id, request.provider, started))
        try:
            provider_request = self._to_provider_request(request)
            provider_artifact = provider.download_history(provider_request)
            completed = completed_at or datetime.now(UTC)
            _require_utc(completed, "completed_at")
            artifact_metadata = self._to_artifact_metadata(provider_artifact, created_at=completed)
            self.events.append(bridge_execution_completed(request.job_id, request.provider, completed))
            return DownloadExecutionResult(
                job_id=request.job_id,
                provider=request.provider,
                status=DownloadExecutionStatus.SUCCEEDED,
                started_at=started,
                completed_at=completed,
                artifacts=(artifact_metadata,),
                metadata=MappingProxyType(dict(metadata or {})),
            )
        except NotImplementedError as exc:
            failed_at = completed_at or datetime.now(UTC)
            _require_utc(failed_at, "failed_at")
            message = str(exc) or "provider historical download is not implemented"
            self.events.append(provider_not_implemented(request.job_id, request.provider, failed_at, message))
            return self._failed_result(
                request,
                started_at=started,
                failed_at=failed_at,
                error_code="PROVIDER_NOT_IMPLEMENTED",
                message=message,
                retryable=False,
                category=ProviderErrorCategory.PERMANENT_FAILURE,
            )
        except ProviderError as exc:
            failed_at = completed_at or datetime.now(UTC)
            _require_utc(failed_at, "failed_at")
            message = str(exc) or exc.__class__.__name__
            self.events.append(bridge_execution_failed(request.job_id, request.provider, failed_at, message))
            return self._failed_result(
                request,
                started_at=started,
                failed_at=failed_at,
                error_code=exc.__class__.__name__.upper(),
                message=message,
                retryable=_is_retryable(exc),
                category=_provider_error_category(exc),
            )

    @staticmethod
    def _to_provider_request(request: DownloadExecutionRequest) -> HistoricalDownloadRequest:
        return HistoricalDownloadRequest(
            asset_id=request.asset_id,
            canonical_symbol=request.canonical_symbol,
            provider_symbol=request.provider_symbol,
            timeframe=request.timeframe,
            time_range=DateTimeRange(start=request.start_time, end=request.end_time),
            contract_version=request.contract_version,
            metadata=request.metadata,
        )

    @staticmethod
    def _to_artifact_metadata(artifact: ProviderArtifact, *, created_at: datetime) -> DownloadArtifactMetadata:
        return DownloadArtifactMetadata(
            artifact_id=artifact.artifact_id,
            artifact_type=_artifact_type(artifact.kind),
            format=_artifact_format(artifact.uri),
            logical_path=artifact.uri,
            checksum=artifact.checksum,
            record_count=None,
            created_at=artifact.created_at or created_at,
            metadata={"provider_id": artifact.provider_id, **dict(artifact.metadata)},
        )

    @staticmethod
    def _failed_result(
        request: DownloadExecutionRequest,
        *,
        started_at: datetime,
        failed_at: datetime,
        error_code: str,
        message: str,
        retryable: bool,
        category: ProviderErrorCategory,
    ) -> DownloadExecutionResult:
        return DownloadExecutionResult(
            job_id=request.job_id,
            provider=request.provider,
            status=DownloadExecutionStatus.FAILED,
            started_at=started_at,
            completed_at=failed_at,
            error=DownloadExecutionError(
                error_code=error_code,
                message=message,
                retryable=retryable,
                provider_error_category=category,
                occurred_at=failed_at,
            ),
        )
