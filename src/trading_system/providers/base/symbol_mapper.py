"""Reusable symbol resolution types."""

from __future__ import annotations

from dataclasses import dataclass

from .types import ResolutionStatus


@dataclass(frozen=True, slots=True)
class SymbolResolutionRequest:
    """Canonical symbol resolution request."""

    asset_id: str
    canonical_symbol: str
    asset_class: str
    provider_id: str


@dataclass(frozen=True, slots=True)
class SymbolResolution:
    """Result of mapping a canonical asset to a provider symbol."""

    provider_id: str
    asset_id: str
    canonical_symbol: str
    status: ResolutionStatus
    provider_symbol: str | None = None
    confidence: float | None = None
    reason: str | None = None

    def __post_init__(self) -> None:
        if self.status == ResolutionStatus.RESOLVED and not self.provider_symbol:
            raise ValueError("resolved symbol mappings require provider_symbol")
        if self.confidence is not None and not 0 <= self.confidence <= 1:
            raise ValueError("confidence must be between 0 and 1")
