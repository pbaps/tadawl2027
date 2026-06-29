"""Provider health models."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Mapping


class HealthStatus(StrEnum):
    """Provider health states defined by the provider interface contract."""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True, slots=True)
class HealthCheckResult:
    """Immutable health check result returned by provider adapters."""

    provider_id: str
    status: HealthStatus
    checked_at: datetime
    reason: str | None = None
    details: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        offset = self.checked_at.utcoffset()
        if self.checked_at.tzinfo is None or offset is None or offset.total_seconds() != 0:
            raise ValueError("checked_at must be timezone-aware UTC")
        object.__setattr__(self, "details", MappingProxyType(dict(self.details)))

    @property
    def is_usable(self) -> bool:
        """Return whether the provider can be considered usable for planning."""

        return self.status in {HealthStatus.HEALTHY, HealthStatus.DEGRADED}
