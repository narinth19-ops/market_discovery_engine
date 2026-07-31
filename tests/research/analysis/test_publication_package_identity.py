from __future__ import annotations

from dataclasses import replace

import pytest

from src.research.analysis.publication_package_domain import (
    PublicationArtifact,
    PublicationManifest,
)
from src.research.analysis.publication_package_identity import (
    MANIFEST_IDENTITY_CONTRACT_VERSION,
    compute_manifest_identity,
    hash_bytes,
    verify_manifest_identity,
)
from tests.research.analysis.test_publication_package_domain import _sha


def _artifact() -> PublicationArtifact:
    content = b"header\n"
    return PublicationArtifact(
        ordinal=0,
        logical_name="registry_members.csv",
        media_type="text/csv; charset=utf-8",
        byte_count=len(content),
        sha256=hash_bytes(content),
        content=content,
    )


def _manifest() -> PublicationManifest:
    artifacts = (_artifact(),)
    values = {
        "publication_package_version": 1,
        "serialized_publication_contract_version": 1,
        "publication_schema_version": 1,
        "publication_identity_contract_version": 1,
        "manifest_identity_contract_version": (
            MANIFEST_IDENTITY_CONTRACT_VERSION
        ),
        "publication_aggregate_identity": _sha("3"),
        "source_reconciled_registry_identity": _sha("4"),
        "artifact_count": 1,
        "artifacts": artifacts,
    }
    return PublicationManifest(
        manifest_identity=compute_manifest_identity(**values),
        **values,
    )


def test_byte_hash_is_deterministic_and_exact() -> None:
    assert hash_bytes(b"abc") == hash_bytes(b"abc")
    assert hash_bytes(b"abc") != hash_bytes(b"abc\n")
    assert hash_bytes(b"abc").startswith("sha256:")


def test_manifest_identity_is_deterministic_and_payload_sensitive() -> None:
    manifest = _manifest()
    first = compute_manifest_identity(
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
    assert first == manifest.manifest_identity
    assert first != compute_manifest_identity(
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
        publication_aggregate_identity=_sha("9"),
        source_reconciled_registry_identity=(
            manifest.source_reconciled_registry_identity
        ),
        artifact_count=manifest.artifact_count,
        artifacts=manifest.artifacts,
    )


def test_manifest_identity_excludes_its_own_stored_value() -> None:
    manifest = _manifest()
    changed = replace(manifest, manifest_identity=_sha("9"))

    assert compute_manifest_identity(
        publication_package_version=changed.publication_package_version,
        serialized_publication_contract_version=(
            changed.serialized_publication_contract_version
        ),
        publication_schema_version=changed.publication_schema_version,
        publication_identity_contract_version=(
            changed.publication_identity_contract_version
        ),
        manifest_identity_contract_version=(
            changed.manifest_identity_contract_version
        ),
        publication_aggregate_identity=(
            changed.publication_aggregate_identity
        ),
        source_reconciled_registry_identity=(
            changed.source_reconciled_registry_identity
        ),
        artifact_count=changed.artifact_count,
        artifacts=changed.artifacts,
    ) == manifest.manifest_identity
    with pytest.raises(ValueError, match="manifest identity"):
        verify_manifest_identity(changed)


def test_manifest_verification_recomputes_identity() -> None:
    manifest = _manifest()
    assert verify_manifest_identity(manifest) is manifest
