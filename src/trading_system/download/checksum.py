"""Checksum contract value objects for archive manifests.

WO-016 validates checksum syntax only. It does not read files, calculate
hashes, create archives, contact providers, parse data, or load databases.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
import re


class ChecksumAlgorithm(StrEnum):
    """Supported checksum algorithms for artifact metadata."""

    SHA256 = "sha256"
    MD5 = "md5"


_HEX_LENGTH_BY_ALGORITHM: dict[ChecksumAlgorithm, int] = {
    ChecksumAlgorithm.SHA256: 64,
    ChecksumAlgorithm.MD5: 32,
}
_HEX_RE = re.compile(r"^[0-9a-f]+$")


@dataclass(frozen=True, slots=True)
class ChecksumValue:
    """Immutable checksum syntax record.

    MD5 is retained only for legacy archive metadata compatibility. New
    artifacts should use SHA-256 when a checksum is available.
    """

    algorithm: ChecksumAlgorithm
    value: str

    def __post_init__(self) -> None:
        algorithm = ChecksumAlgorithm(self.algorithm)
        normalized = self.value.strip().lower()
        if not normalized:
            raise ValueError("checksum value is required")
        expected_length = _HEX_LENGTH_BY_ALGORITHM[algorithm]
        if len(normalized) != expected_length:
            raise ValueError(f"{algorithm.value} checksum must contain {expected_length} hexadecimal characters")
        if _HEX_RE.fullmatch(normalized) is None:
            raise ValueError("checksum value must be lowercase hexadecimal")
        object.__setattr__(self, "algorithm", algorithm)
        object.__setattr__(self, "value", normalized)

    @property
    def reference(self) -> str:
        """Return the canonical algorithm-qualified checksum reference."""

        return f"{self.algorithm.value}:{self.value}"
