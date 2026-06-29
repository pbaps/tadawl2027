"""Artifact manifest validation helpers.

Validators inspect metadata objects only. They do not check file existence,
read content, calculate hashes, contact providers, parse datasets, or persist
records.
"""

from __future__ import annotations

from dataclasses import dataclass

from .archive_manifest import ArchiveManifest
from .archive_layout import validate_logical_path


@dataclass(frozen=True, slots=True)
class ArtifactValidationResult:
    """Immutable validation outcome for an archive manifest."""

    is_valid: bool
    errors: tuple[str, ...] = ()


def validate_manifest(manifest: ArchiveManifest, *, expected_contract_version: str | None = None) -> ArtifactValidationResult:
    """Return metadata-only validation for a manifest."""

    errors: list[str] = []
    for field_name in ("manifest_id", "job_id", "provider", "artifact_id", "logical_path", "contract_version"):
        if not getattr(manifest, field_name):
            errors.append(f"{field_name} is required")
    try:
        validate_logical_path(manifest.logical_path)
    except ValueError as exc:
        errors.append(str(exc))
    if manifest.checksum.algorithm is not manifest.checksum_algorithm:
        errors.append("checksum algorithm mismatch")
    if expected_contract_version is not None and manifest.contract_version != expected_contract_version:
        errors.append("contract version mismatch")
    if not manifest.logical_path.endswith(manifest.artifact_id):
        errors.append("logical path must end with artifact_id")
    return ArtifactValidationResult(is_valid=not errors, errors=tuple(errors))


class ArtifactManifestValidator:
    """Metadata-only validator for archive manifests."""

    def __init__(self, *, expected_contract_version: str) -> None:
        if not expected_contract_version:
            raise ValueError("expected_contract_version is required")
        self.expected_contract_version = expected_contract_version

    def validate(self, manifest: ArchiveManifest) -> ArtifactValidationResult:
        """Validate one manifest against the configured contract version."""

        return validate_manifest(manifest, expected_contract_version=self.expected_contract_version)
