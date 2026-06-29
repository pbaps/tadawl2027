"""Provider-independent logical archive layout rules.

Layout objects describe abstract archive locations only. They intentionally do
not create directories, write files, inspect local paths, or perform provider
communication.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import re


_ALLOWED_SEGMENT_RE = re.compile(r"^[A-Za-z0-9_.=-]+$")


def validate_logical_path(logical_path: str) -> None:
    """Validate that a path is an abstract archive path, not an OS path."""

    if not logical_path:
        raise ValueError("logical_path is required")
    if logical_path.startswith(("/", "\\")):
        raise ValueError("logical_path must be relative and abstract")
    if "\\" in logical_path:
        raise ValueError("logical_path must use forward slashes only")
    if "://" in logical_path or ":" in logical_path:
        raise ValueError("logical_path must not contain URI schemes or drive prefixes")
    parts = logical_path.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        raise ValueError("logical_path contains an invalid segment")
    for part in parts:
        if _ALLOWED_SEGMENT_RE.fullmatch(part) is None:
            raise ValueError(f"logical_path contains unsupported segment: {part}")


@dataclass(frozen=True, slots=True)
class ArchiveLayoutKey:
    """Inputs used to describe a future artifact's logical archive location."""

    provider: str
    asset_id: str
    timeframe: str
    timestamp: datetime
    artifact_type: str
    artifact_id: str

    def __post_init__(self) -> None:
        for field_name in ("provider", "asset_id", "timeframe", "artifact_type", "artifact_id"):
            value = getattr(self, field_name)
            if not value:
                raise ValueError(f"{field_name} is required")
            if _ALLOWED_SEGMENT_RE.fullmatch(value) is None:
                raise ValueError(f"{field_name} contains unsupported characters")
        offset = self.timestamp.utcoffset()
        if self.timestamp.tzinfo is None or offset is None or offset.total_seconds() != 0:
            raise ValueError("timestamp must be timezone-aware UTC")


@dataclass(frozen=True, slots=True)
class LogicalArchiveLayout:
    """Pure logical layout builder for archive metadata."""

    root: str = "archive"

    def __post_init__(self) -> None:
        if not self.root:
            raise ValueError("root is required")
        if _ALLOWED_SEGMENT_RE.fullmatch(self.root) is None:
            raise ValueError("root contains unsupported characters")

    def describe(self, key: ArchiveLayoutKey) -> str:
        """Return a logical relative path string without creating anything."""

        path = "/".join(
            (
                self.root,
                key.provider,
                key.asset_id,
                key.timeframe,
                f"year={key.timestamp.year:04d}",
                f"month={key.timestamp.month:02d}",
                key.artifact_type,
                key.artifact_id,
            )
        )
        validate_logical_path(path)
        return path
