"""Database load executor skeleton.

The executor coordinates load plan preparation with the approved session boundary
and PostgreSQL connection adapter. It does not run database statements, persist
ORM objects, manage retry engines, touch files, communicate with providers, or
implement trading behavior.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from .load_execution_events import LoadExecutionEvent, LoadExecutionEventType
from .load_execution_models import LoadExecutionResult, LoadExecutionState
from .load_models import LoadStatus
from .load_plan import LoadPlan, LoadPlanError
from .loader import DatabaseLoader
from .postgres_adapter import PostgresConnectionAdapter
from .postgres_models import PostgresConnectionState, PostgresHealthStatus
from .session import DatabaseSessionBoundary
from .session_models import DatabaseSessionState


class LoadExecutionError(RuntimeError):
    """Raised when a load execution lifecycle prerequisite is invalid."""


@dataclass(slots=True)
class DatabaseLoadExecutor:
    """Provider-independent database load executor skeleton."""

    executor_id: str = field(default_factory=lambda: f"load-executor-{uuid4()}")

    def __post_init__(self) -> None:
        if not self.executor_id:
            raise ValueError("executor_id is required")

    def execute(
        self,
        plan: LoadPlan,
        *,
        loader: DatabaseLoader,
        session_boundary: DatabaseSessionBoundary,
        connection_adapter: PostgresConnectionAdapter,
    ) -> tuple[LoadExecutionResult, tuple[LoadExecutionEvent, ...]]:
        """Prepare a load execution without performing data persistence."""

        execution_id = f"load-execution-{uuid4()}"
        started_at = datetime.now(UTC)
        events: list[LoadExecutionEvent] = [
            LoadExecutionEvent(
                event_type=LoadExecutionEventType.STARTED,
                execution_id=execution_id,
                plan_id=plan.plan_id,
                occurred_at=started_at,
                metadata={"executor_id": self.executor_id},
            )
        ]
        session_opened = False
        connection_opened = False
        session_id: str | None = None
        connection_id: str | None = None
        try:
            self._validate_plan_is_approved(plan)
            session_metadata, _ = session_boundary.open_session()
            session_opened = True
            session_id = session_metadata.session_id
            connection_metadata, _ = connection_adapter.open_connection()
            connection_opened = True
            connection_id = connection_metadata.connection_id
            health_status, _ = connection_adapter.health_check()
            if health_status is not PostgresHealthStatus.HEALTHY:
                raise LoadExecutionError("connection health must be healthy before load preparation")
            loader.validate_load_plan(plan)
            preparation_result, _ = loader.prepare_load_execution(plan)
            if preparation_result.status is not LoadStatus.PREPARED:
                raise LoadExecutionError(preparation_result.message or "load preparation did not complete")
            prepared_at = datetime.now(UTC)
            events.append(
                LoadExecutionEvent(
                    event_type=LoadExecutionEventType.PREPARED,
                    execution_id=execution_id,
                    plan_id=plan.plan_id,
                    occurred_at=prepared_at,
                    session_id=session_id,
                    connection_id=connection_id,
                    metadata={"loader_id": loader.loader_id},
                )
            )
            self._close_active_boundaries(connection_adapter, session_boundary, connection_opened, session_opened)
            completed_at = datetime.now(UTC)
            events.append(
                LoadExecutionEvent(
                    event_type=LoadExecutionEventType.COMPLETED,
                    execution_id=execution_id,
                    plan_id=plan.plan_id,
                    occurred_at=completed_at,
                    session_id=session_id,
                    connection_id=connection_id,
                    metadata={"outcome": "prepared"},
                )
            )
            result = LoadExecutionResult(
                execution_id=execution_id,
                plan_id=plan.plan_id,
                state=LoadExecutionState.COMPLETED,
                session_id=session_id,
                connection_id=connection_id,
                started_at=started_at,
                completed_at=completed_at,
                outcome="prepared",
                metadata={"executor_id": self.executor_id},
            )
            return result, tuple(events)
        except Exception as exc:
            self._close_active_boundaries(connection_adapter, session_boundary, connection_opened, session_opened, suppress=True)
            failed_at = datetime.now(UTC)
            message = self._safe_message(exc)
            events.append(
                LoadExecutionEvent(
                    event_type=LoadExecutionEventType.FAILED,
                    execution_id=execution_id,
                    plan_id=plan.plan_id,
                    occurred_at=failed_at,
                    session_id=session_id,
                    connection_id=connection_id,
                    message=message,
                    metadata={"executor_id": self.executor_id},
                )
            )
            result = LoadExecutionResult(
                execution_id=execution_id,
                plan_id=plan.plan_id,
                state=LoadExecutionState.FAILED,
                session_id=session_id,
                connection_id=connection_id,
                started_at=started_at,
                failed_at=failed_at,
                outcome="failed",
                message=message,
                metadata={"executor_id": self.executor_id},
            )
            return result, tuple(events)

    def _validate_plan_is_approved(self, plan: LoadPlan) -> None:
        if plan.metadata.get("approved") is not True:
            raise LoadPlanError("load plan must be approved before execution preparation")

    def _close_active_boundaries(
        self,
        connection_adapter: PostgresConnectionAdapter,
        session_boundary: DatabaseSessionBoundary,
        connection_opened: bool,
        session_opened: bool,
        *,
        suppress: bool = False,
    ) -> None:
        try:
            if connection_opened and connection_adapter.report_state() is PostgresConnectionState.OPEN:
                connection_adapter.close_connection()
            if session_opened and session_boundary.report_state() is DatabaseSessionState.OPEN:
                session_boundary.close_session()
        except Exception:
            if not suppress:
                raise

    def _safe_message(self, exc: Exception) -> str:
        message = str(exc) or exc.__class__.__name__
        forbidden_fragments = ("password=", "passwd=", "pwd=", "secret=", "token=")
        lowered = message.lower()
        if any(fragment in lowered for fragment in forbidden_fragments):
            return "load execution failed with redacted message"
        return message
