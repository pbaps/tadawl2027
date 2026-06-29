"""Abstract database loader preparation boundary.

The loader foundation validates immutable load plans and produces immutable
preparation results. It does not execute database statements, connect to
PostgreSQL, manage transactions, persist ORM objects, touch files, communicate
with providers, start concurrent workers, or implement trading logic.
"""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from datetime import UTC, datetime

from .load_events import LoadEvent, LoadEventType
from .load_models import LoadPreparationResult, LoadStatus, LoadValidationRequirement
from .load_plan import LoadPlan, LoadPlanError


@dataclass(frozen=True, slots=True)
class DatabaseLoader(ABC):
    """Provider-independent abstract loader foundation."""

    loader_id: str

    def __post_init__(self) -> None:
        if not self.loader_id:
            raise ValueError("loader_id is required")

    def validate_load_plan(self, plan: LoadPlan) -> None:
        """Validate load plan metadata without executing it."""

        if LoadValidationRequirement.INTEGRITY_PASSED not in plan.validation_requirements:
            raise LoadPlanError("integrity validation requirement is mandatory")
        if plan.source.integrity_status != "passed":
            raise LoadPlanError("source integrity status must be passed")
        if plan.expected_record_count is not None and plan.source.record_count is not None:
            if plan.expected_record_count != plan.source.record_count:
                raise LoadPlanError("expected record count must match source record count when both are present")
        if not plan.destination.schema_name or not plan.destination.table_name:
            raise LoadPlanError("destination must include schema and table names")

    def prepare_load_execution(self, plan: LoadPlan) -> tuple[LoadPreparationResult, tuple[LoadEvent, ...]]:
        """Prepare an immutable load result and events without database execution."""

        started_at = datetime.now(UTC)
        planned = LoadEvent(
            event_type=LoadEventType.LOAD_PLANNED,
            load_id=plan.load_request.load_id,
            plan_id=plan.plan_id,
            occurred_at=started_at,
            metadata={"loader_id": self.loader_id, "destination": plan.destination.logical_name},
        )
        try:
            self.validate_load_plan(plan)
        except Exception as exc:
            failed_at = datetime.now(UTC)
            result = LoadPreparationResult(
                load_id=plan.load_request.load_id,
                plan_id=plan.plan_id,
                status=LoadStatus.FAILED,
                prepared_at=failed_at,
                message=str(exc),
                metadata={"loader_id": self.loader_id},
            )
            failed = LoadEvent(
                event_type=LoadEventType.LOAD_PREPARATION_FAILED,
                load_id=plan.load_request.load_id,
                plan_id=plan.plan_id,
                occurred_at=failed_at,
                message=str(exc),
            )
            return result, (planned, failed)
        prepared_at = datetime.now(UTC)
        result = LoadPreparationResult(
            load_id=plan.load_request.load_id,
            plan_id=plan.plan_id,
            status=LoadStatus.PREPARED,
            prepared_at=prepared_at,
            metadata={"loader_id": self.loader_id, "strategy": plan.strategy.value},
        )
        prepared = LoadEvent(
            event_type=LoadEventType.LOAD_PREPARED,
            load_id=plan.load_request.load_id,
            plan_id=plan.plan_id,
            occurred_at=prepared_at,
            metadata={"status": result.status.value},
        )
        return result, (planned, prepared)
