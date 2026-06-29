"""Provider SDK namespace.

This package exposes shared provider SDK abstractions, provider skeletons, and
provider-independent conformance helpers.
"""

from .conformance import ProviderConformanceValidator
from .conformance_rules import ConformanceResult, ConformanceViolation

__all__ = [
    "ProviderConformanceValidator",
    "ConformanceResult",
    "ConformanceViolation",
]
