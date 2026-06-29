"""Database loader foundation package.

WO-025 defines provider-independent contracts, plans, events, and an abstract
loader boundary for future database loading. It does not execute database
statements, connect to PostgreSQL, persist ORM objects, perform filesystem IO,
communicate with providers, or implement trading logic.
"""


from .postgres_adapter import PostgresConnectionAdapter, PostgresConnectionError
from .postgres_events import PostgresConnectionEvent, PostgresConnectionEventType
from .postgres_models import (
    PostgresConnectionConfiguration,
    PostgresConnectionMetadata,
    PostgresConnectionState,
    PostgresHealthStatus,
)
from .load_contract import LoadContractVersion, LoadMetadata, LoadRequest, LoadSource, LoadTarget
from .load_events import LoadEvent, LoadEventType
from .load_models import LoadPreparationResult, LoadStatus, LoadValidationRequirement
from .load_plan import LoadPlan, LoadPlanError
from .loader import DatabaseLoader
from .session import DatabaseSessionBoundary, DatabaseSessionError
from .session_events import DatabaseSessionEvent, DatabaseSessionEventType
from .session_models import DatabaseSessionConfiguration, DatabaseSessionMetadata, DatabaseSessionState

__all__ = [
    "PostgresConnectionAdapter",
    "PostgresConnectionConfiguration",
    "PostgresConnectionError",
    "PostgresConnectionEvent",
    "PostgresConnectionEventType",
    "PostgresConnectionMetadata",
    "PostgresConnectionState",
    "PostgresHealthStatus",
    "DatabaseLoader",
    "DatabaseSessionBoundary",
    "DatabaseSessionConfiguration",
    "DatabaseSessionError",
    "DatabaseSessionEvent",
    "DatabaseSessionEventType",
    "DatabaseSessionMetadata",
    "DatabaseSessionState",
    "LoadContractVersion",
    "LoadEvent",
    "LoadEventType",
    "LoadMetadata",
    "LoadPlan",
    "LoadPlanError",
    "LoadPreparationResult",
    "LoadRequest",
    "LoadSource",
    "LoadStatus",
    "LoadTarget",
    "LoadValidationRequirement",
]
