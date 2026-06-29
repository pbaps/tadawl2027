"""Provider-independent raw archive write planner.

The planner converts artifact/parser/manifest metadata into immutable archive
write plans. It never performs filesystem IO, directory creation, archive
creation, checksum calculation, provider communication, parsing, database work,
concurrency runtime, process runtime, or trading logic.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import uuid4

from trading_system.providers.base.types import ProviderArtifact
from trading_system.providers.dukascopy.parser_models import ParsedDukascopyResponse

from .archive_layout import validate_logical_path
from .archive_manifest import ArchiveManifest
from .archive_write_events import ArchiveWriteEvent, archive_write_planned, archive_write_planning_failed
from .archive_write_plan import ArchiveWritePlan, PlannedArchiveFormat, PlannedArchiveLocation, PlannedArtifact
from .checksum import ChecksumAlgorithm


class ArchiveWritePlanningError(ValueError):
    """Raised when metadata cannot produce a valid archive write plan."""


def _require_utc(value: datetime, field_name: str) -> None:
    offset = value.utcoffset()
    if value.tzinfo is None or offset is None or offset.total_seconds() != 0:
        raise ValueError(f"{field_name} must be timezone-aware UTC")


@dataclass(frozen=True, slots=True)
class ArchiveWritePlanningResult:
    """Immutable result of a metadata-only planning attempt."""

    plan: ArchiveWritePlan | None
    events: tuple[ArchiveWriteEvent, ...]

    @property
    def is_success(self) -> bool:
        """Return whether planning produced a plan."""

        return self.plan is not None


@dataclass(frozen=True, slots=True)
class ArchiveWritePlanner:
    """Create archive write plans from provider artifact, parser output, and manifest metadata."""

    default_format: PlannedArchiveFormat = PlannedArchiveFormat.JSON
    default_checksum_algorithm: ChecksumAlgorithm = ChecksumAlgorithm.SHA256

    def plan_write(
        self,
        *,
        provider_artifact: ProviderArtifact,
        parsed_response: ParsedDukascopyResponse,
        manifest: ArchiveManifest,
        planned_at: datetime,
    ) -> ArchiveWritePlanningResult:
        """Return an immutable write plan and planning event.

        The method validates metadata compatibility only. It does not inspect or
        create any filesystem resources.
        """

        try:
            plan = self._build_plan(
                provider_artifact=provider_artifact,
                parsed_response=parsed_response,
                manifest=manifest,
                planned_at=planned_at,
            )
        except Exception as exc:
            job_id = getattr(manifest, "job_id", "unknown") or "unknown"
            artifact_id = getattr(manifest, "artifact_id", None)
            return ArchiveWritePlanningResult(
                plan=None,
                events=(
                    archive_write_planning_failed(
                        job_id=job_id,
                        artifact_id=artifact_id,
                        occurred_at=planned_at,
                        message=str(exc),
                    ),
                ),
            )
        return ArchiveWritePlanningResult(
            plan=plan,
            events=(
                archive_write_planned(
                    job_id=plan.job_id,
                    artifact_id=plan.artifact_id,
                    occurred_at=planned_at,
                    metadata={"plan_id": plan.plan_id},
                ),
            ),
        )

    def _build_plan(
        self,
        *,
        provider_artifact: ProviderArtifact,
        parsed_response: ParsedDukascopyResponse,
        manifest: ArchiveManifest,
        planned_at: datetime,
    ) -> ArchiveWritePlan:
        _require_utc(planned_at, "planned_at")
        self._validate_compatibility(provider_artifact, parsed_response, manifest)
        validate_logical_path(manifest.logical_path)

        planned_format = self._resolve_format(provider_artifact)
        filename = self._logical_filename(manifest.artifact_id, planned_format)
        location = PlannedArchiveLocation(logical_path=manifest.logical_path, logical_filename=filename)
        artifact = PlannedArtifact(
            artifact_id=manifest.artifact_id,
            artifact_type=manifest.artifact_type.value,
            location=location,
            planned_format=planned_format,
            planned_checksum_algorithm=manifest.checksum_algorithm,
            metadata={
                "provider_artifact_id": provider_artifact.artifact_id,
                "parser_record_count": len(parsed_response.raw_records),
                "source_uri": provider_artifact.uri,
            },
        )
        return ArchiveWritePlan(
            plan_id=f"archive-plan-{uuid4().hex}",
            job_id=manifest.job_id,
            provider=manifest.provider,
            artifact_id=manifest.artifact_id,
            manifest_id=manifest.manifest_id,
            parsed_symbol=parsed_response.symbol,
            timeframe=parsed_response.timeframe,
            planned_artifact=artifact,
            created_at=planned_at,
            contract_version=manifest.contract_version,
            planned_metadata={
                "parser_contract_version": parsed_response.payload_metadata.contract_version,
                "manifest_contract_version": manifest.contract_version,
                "provider_artifact_kind": provider_artifact.kind.value,
            },
        )

    def _validate_compatibility(
        self,
        provider_artifact: ProviderArtifact,
        parsed_response: ParsedDukascopyResponse,
        manifest: ArchiveManifest,
    ) -> None:
        if provider_artifact.artifact_id != manifest.artifact_id:
            raise ArchiveWritePlanningError("provider artifact id must match manifest artifact_id")
        if provider_artifact.provider_id != manifest.provider:
            raise ArchiveWritePlanningError("provider artifact provider must match manifest provider")
        if parsed_response.provider != manifest.provider:
            raise ArchiveWritePlanningError("parser provider must match manifest provider")
        if parsed_response.payload_metadata.provider != parsed_response.provider:
            raise ArchiveWritePlanningError("parser metadata provider must match parser provider")
        if parsed_response.payload_metadata.symbol != parsed_response.symbol:
            raise ArchiveWritePlanningError("parser metadata symbol must match parsed symbol")
        if parsed_response.payload_metadata.timeframe != parsed_response.timeframe:
            raise ArchiveWritePlanningError("parser metadata timeframe must match parsed timeframe")
        if parsed_response.payload_metadata.contract_version != manifest.contract_version:
            raise ArchiveWritePlanningError("parser and manifest contract versions must match")
        if manifest.metadata.get("provider_symbol") and manifest.metadata["provider_symbol"] != parsed_response.symbol:
            raise ArchiveWritePlanningError("manifest provider_symbol must match parsed symbol")
        if manifest.metadata.get("timeframe") and manifest.metadata["timeframe"] != parsed_response.timeframe:
            raise ArchiveWritePlanningError("manifest timeframe must match parsed timeframe")

    def _resolve_format(self, provider_artifact: ProviderArtifact) -> PlannedArchiveFormat:
        raw_format: Any = provider_artifact.metadata.get("format") or provider_artifact.metadata.get("artifact_format") or self.default_format
        return PlannedArchiveFormat(raw_format)

    @staticmethod
    def _logical_filename(artifact_id: str, planned_format: PlannedArchiveFormat) -> str:
        return f"{artifact_id}.{planned_format.value}"
