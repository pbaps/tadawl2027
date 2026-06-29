"""Provider-neutral historical download execution statuses.

WO-015 defines contract values only. It does not execute downloads, perform
provider communication, parse files, write files, or load databases.
"""

from __future__ import annotations

from enum import StrEnum


class DownloadExecutionStatus(StrEnum):
    """Official status values for provider-neutral execution results."""

    NOT_STARTED = "not_started"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PARTIAL = "partial"
