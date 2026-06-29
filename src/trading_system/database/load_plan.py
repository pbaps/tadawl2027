"""Database load planning records.

Load plans describe how an integrity-verified archive artifact could be loaded
later. They do not generate statements, connect to databases, use ORM
persistence, perform filesystem IO, communicate with providers, or execute
trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from types import MappingProxyType
from typing import Any, Mapping

from .load_contract import LoadRequest, LoadSource, LoadTarget
from .load_models import LoadStrategy, LoadValidationRequirement, require_utc


class LoadPlanError(ValueError):
    """Raised when a load plan violates the approved contract."""


@dataclass(frozen=True, slots=True)
class LoadPlan:
    """Immutable plan for a future database load preparation."""

    plan_id: str
    load_request: LoadRequest
    source: LoadSource
    destination: LoadTarget
    strategy: LoadStrategy
    expected_record_count: int | None
    validation_requirements: tuple[LoadValidationRequirement, ...]
    planned_at: datetime
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.plan_id:
            raise LoadPlanError("plan_id is required")
        if self.source != self.load_request.source:
            raise LoadPlanError("plan source must match load request source")
        if self.destination != self.load_request.target:
            raise LoadPlanError("plan destination must match load request target")
        strategy = LoadStrategy(self.strategy)
        if self.expected_record_count is not None and self.expected_record_count < 0:
            raise LoadPlanError("expected_record_count must be non-negative")
        requirements = tuple(LoadValidationRequirement(item) for item in self.validation_requirements)
        if not requirements:
            raise LoadPlanError("at least one validation requirement is required")
        if LoadValidationRequirement.INTEGRITY_PASSED not in requirements:
            raise LoadPlanError("integrity validation requirement is mandatory")
        require_utc(self.planned_at, "planned_at")
        object.__setattr__(self, "strategy", strategy)
        object.__setattr__(self, "validation_requirements", requirements)
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
