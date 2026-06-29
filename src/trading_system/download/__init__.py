"""Download foundation package.

This package contains provider-independent lifecycle, orchestration, execution
contract, artifact manifest, archive writing, worker skeleton, and provider execution bridge components. It does not
implement download execution, provider communication, parsing, persistence,
retention, compression, threading, multiprocessing, or trading logic.
"""

from .archive_layout import ArchiveLayoutKey, LogicalArchiveLayout
from .archive_manifest import ArchiveArtifactType, ArchiveManifest
from .archive_write_events import ArchiveWriteEvent, ArchiveWriteEventType
from .archive_write_plan import ArchiveWritePlan, PlannedArchiveFormat, PlannedArchiveLocation, PlannedArtifact
from .archive_write_planner import ArchiveWritePlanner, ArchiveWritePlanningError, ArchiveWritePlanningResult
from .archive_writer import ArchiveWriteError, ArchiveWriteResult, ArchiveWriterEvent, ArchiveWriterEventType, ArchiveWriterResult, RawArchiveWriter
from .storage import LocalFilesystemStorage, Storage, StorageError, StoragePathError, StorageWriteError
from .storage_models import StorageWriteReceipt, StorageWriteRequest, StorageWriteStatus
from .artifact_validator import ArtifactManifestValidator, ArtifactValidationResult, validate_manifest
from .checksum import ChecksumAlgorithm, ChecksumValue
from .execution_bridge import ProviderExecutionBridge
from .execution_bridge_events import BridgeEvent, BridgeEventType
from .execution_contract import DownloadArtifactFormat, DownloadArtifactMetadata, DownloadArtifactType, DownloadExecutionRequest, DownloadExecutionResult
from .execution_errors import DownloadExecutionError, ProviderErrorCategory
from .execution_status import DownloadExecutionStatus
from .job import HistoricalDownloadJob
from .job_manager import HistoricalDownloadJobManager
from .job_queue import InMemoryJobQueue
from .job_state import JobState
from .orchestrator import HistoricalDownloadOrchestrator
from .provider_selector import ProviderSelection, StaticProviderSelector
from .worker import DownloadExecutionContext, HistoricalDownloadWorker
from .worker_events import WorkerEvent, WorkerEventType
from .worker_state import WorkerState

__all__ = [
    "ArchiveArtifactType",
    "ArchiveLayoutKey",
    "ArchiveManifest",
    "ArchiveWriteEvent",
    "ArchiveWriteEventType",
    "ArchiveWritePlan",
    "ArchiveWritePlanner",
    "ArchiveWritePlanningError",
    "ArchiveWritePlanningResult",
    "PlannedArchiveFormat",
    "PlannedArchiveLocation",
    "PlannedArtifact",
    "ArchiveWriteError",
    "ArchiveWriteResult",
    "ArchiveWriterEvent",
    "ArchiveWriterEventType",
    "ArchiveWriterResult",
    "RawArchiveWriter",
    "LocalFilesystemStorage",
    "Storage",
    "StorageError",
    "StoragePathError",
    "StorageWriteError",
    "StorageWriteReceipt",
    "StorageWriteRequest",
    "StorageWriteStatus",
    "ArtifactManifestValidator",
    "ArtifactValidationResult",
    "ChecksumAlgorithm",
    "ChecksumValue",
    "DownloadArtifactFormat",
    "DownloadArtifactMetadata",
    "DownloadArtifactType",
    "DownloadExecutionContext",
    "DownloadExecutionError",
    "DownloadExecutionRequest",
    "DownloadExecutionResult",
    "DownloadExecutionStatus",
    "HistoricalDownloadJob",
    "HistoricalDownloadJobManager",
    "HistoricalDownloadOrchestrator",
    "HistoricalDownloadWorker",
    "InMemoryJobQueue",
    "JobState",
    "LogicalArchiveLayout",
    "ProviderErrorCategory",
    "ProviderExecutionBridge",
    "BridgeEvent",
    "BridgeEventType",
    "ProviderSelection",
    "StaticProviderSelector",
    "WorkerEvent",
    "WorkerEventType",
    "WorkerState",
    "validate_manifest",
]
