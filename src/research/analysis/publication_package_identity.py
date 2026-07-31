from __future__ import annotations

import hashlib

from src.research.analysis.publication_package_domain import (
    PublicationArtifact,
    PublicationManifest,
)
from src.research.provenance.canonical import compute_research_run_id


MANIFEST_IDENTITY_CONTRACT_VERSION = 1


def hash_bytes(content: bytes) -> str:
    if not isinstance(content, bytes):
        raise ValueError("hash input must be bytes")
    return f"sha256:{hashlib.sha256(content).hexdigest()}"


def compute_manifest_identity(
    *,
    publication_package_version: int,
    serialized_publication_contract_version: int,
    publication_schema_version: int,
    publication_identity_contract_version: int,
    manifest_identity_contract_version: int,
    publication_aggregate_identity: str,
    source_reconciled_registry_identity: str,
    artifact_count: int,
    artifacts: tuple[PublicationArtifact, ...],
) -> str:
    return compute_research_run_id(
        {
            "publication_package_version": publication_package_version,
            "serialized_publication_contract_version": (
                serialized_publication_contract_version
            ),
            "publication_schema_version": publication_schema_version,
            "publication_identity_contract_version": (
                publication_identity_contract_version
            ),
            "manifest_identity_contract_version": (
                manifest_identity_contract_version
            ),
            "publication_aggregate_identity": (
                publication_aggregate_identity
            ),
            "source_reconciled_registry_identity": (
                source_reconciled_registry_identity
            ),
            "artifact_count": artifact_count,
            "artifacts": [
                {
                    "ordinal": value.ordinal,
                    "logical_name": value.logical_name,
                    "media_type": value.media_type,
                    "byte_count": value.byte_count,
                    "sha256": value.sha256,
                }
                for value in artifacts
            ],
        }
    )


def verify_manifest_identity(
    manifest: PublicationManifest,
) -> PublicationManifest:
    if not isinstance(manifest, PublicationManifest):
        raise ValueError("invalid publication manifest")
    if (
        manifest.manifest_identity_contract_version
        != MANIFEST_IDENTITY_CONTRACT_VERSION
    ):
        raise ValueError("unsupported manifest identity version")
    expected = compute_manifest_identity(
        publication_package_version=manifest.publication_package_version,
        serialized_publication_contract_version=(
            manifest.serialized_publication_contract_version
        ),
        publication_schema_version=manifest.publication_schema_version,
        publication_identity_contract_version=(
            manifest.publication_identity_contract_version
        ),
        manifest_identity_contract_version=(
            manifest.manifest_identity_contract_version
        ),
        publication_aggregate_identity=(
            manifest.publication_aggregate_identity
        ),
        source_reconciled_registry_identity=(
            manifest.source_reconciled_registry_identity
        ),
        artifact_count=manifest.artifact_count,
        artifacts=manifest.artifacts,
    )
    if expected != manifest.manifest_identity:
        raise ValueError("manifest identity mismatch")
    return manifest
