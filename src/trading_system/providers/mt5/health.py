"""MT5 health skeleton.

No real health check is performed in WO-011. The result is a static skeleton
state indicating that terminal communication has not been implemented yet.
"""

from __future__ import annotations

from datetime import UTC, datetime

from trading_system.providers.base import HealthCheckResult, HealthStatus

from .capabilities import MT5_PROVIDER_ID


def skeleton_health_check() -> HealthCheckResult:
    """Return a provider-neutral skeleton health result without communication."""

    return HealthCheckResult(
        provider_id=MT5_PROVIDER_ID,
        status=HealthStatus.DEGRADED,
        checked_at=datetime.now(UTC),
        reason="MT5 adapter skeleton only; terminal health is not implemented.",
        details={"scope": "skeleton", "external_communication": False, "terminal_check": False},
    )
