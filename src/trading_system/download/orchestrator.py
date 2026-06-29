"""Historical download orchestration without download execution."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from types import MappingProxyType
from typing import Any, Mapping

from .job_manager import HistoricalDownloadJobManager
from .job_state import JobState
from .orchestrator_events import (
    OrchestratorEvent,
    job_assigned,
    orchestration_completed,
    provider_rejected,
    provider_selected,
)
from .provider_selector import NoProviderAvailable, ProviderSelection, StaticProviderSelector


@dataclass(frozen=True, slots=True)
class ProviderReservation:
    """Logical provider reservation for a selected job."""

    reservation_id: str
    job_id: str
    provider_id: str
    reserved_at: datetime
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        offset = self.reserved_at.utcoffset()
        if self.reserved_at.tzinfo is None or offset is None or offset.total_seconds() != 0:
            raise ValueError("reserved_at must be timezone-aware UTC")
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True, slots=True)
class OrchestrationResult:
    """Result of assigning a running job to a provider."""

    job_id: str
    provider_id: str
    provider_symbol: str
    native_timeframe: str | None
    requires_aggregation: bool
    reservation: ProviderReservation


class HistoricalDownloadOrchestrator:
    """Coordinate queued jobs with provider selection only.

    The orchestrator receives queued jobs from the job manager, validates static
    provider capabilities, creates a logical reservation, and emits immutable
    events. It never executes downloads, parses files, writes to storage, or
    calls provider communication methods.
    """

    def __init__(self, *, job_manager: HistoricalDownloadJobManager, provider_selector: StaticProviderSelector) -> None:
        self._job_manager = job_manager
        self._provider_selector = provider_selector
        self._events: list[OrchestratorEvent] = []
        self._reservations: dict[str, ProviderReservation] = {}

    @property
    def events(self) -> tuple[OrchestratorEvent, ...]:
        """Return immutable snapshot of orchestration events."""

        return tuple(self._events)

    @property
    def reservations(self) -> Mapping[str, ProviderReservation]:
        """Return current logical provider reservations by job id."""

        return MappingProxyType(dict(self._reservations))

    def orchestrate_next(self, *, occurred_at: datetime | None = None) -> OrchestrationResult | None:
        """Assign the next queued job to a statically selected provider.

        When no queued job exists, ``None`` is returned. When no provider can
        satisfy the job, the running job is marked failed and the selector error
        is raised to the caller.
        """

        event_time = occurred_at or datetime.now(UTC)
        job = self._job_manager.dequeue(occurred_at=event_time)
        if job is None:
            return None
        if job.state is not JobState.RUNNING:
            raise ValueError("orchestrator can only assign running jobs returned by the job manager")
        try:
            selection = self._provider_selector.select(job)
        except NoProviderAvailable:
            self._job_manager.fail(job.job_id, reason="no provider satisfies the job", occurred_at=event_time)
            self._events.append(orchestration_completed(job.job_id, None, event_time, reason="provider selection failed"))
            raise

        self._emit_rejections(job.job_id, selection, event_time)
        self._events.append(provider_selected(job.job_id, selection.provider_id, event_time, reason="static capability match"))
        reservation = self._reserve(selection, event_time)
        self._events.append(
            job_assigned(
                job.job_id,
                selection.provider_id,
                event_time,
                metadata={
                    "provider_symbol": selection.provider_symbol,
                    "native_timeframe": selection.native_timeframe,
                    "requires_aggregation": selection.requires_aggregation,
                },
            )
        )
        self._events.append(orchestration_completed(job.job_id, selection.provider_id, event_time, reason="assigned"))
        return OrchestrationResult(
            job_id=job.job_id,
            provider_id=selection.provider_id,
            provider_symbol=selection.provider_symbol,
            native_timeframe=selection.native_timeframe,
            requires_aggregation=selection.requires_aggregation,
            reservation=reservation,
        )

    def _emit_rejections(self, job_id: str, selection: ProviderSelection, occurred_at: datetime) -> None:
        for rejection in selection.rejections:
            self._events.append(provider_rejected(job_id, rejection.provider_id, occurred_at, reason=rejection.reason))

    def _reserve(self, selection: ProviderSelection, occurred_at: datetime) -> ProviderReservation:
        reservation = ProviderReservation(
            reservation_id=f"reservation:{selection.provider_id}:{selection.job_id}",
            job_id=selection.job_id,
            provider_id=selection.provider_id,
            reserved_at=occurred_at,
            metadata={
                "provider_symbol": selection.provider_symbol,
                "native_timeframe": selection.native_timeframe,
                "requires_aggregation": selection.requires_aggregation,
            },
        )
        self._reservations[selection.job_id] = reservation
        return reservation
