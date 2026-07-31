from __future__ import annotations

from dataclasses import FrozenInstanceError, replace

import pytest

from src.research.analysis.publication_package_domain import (
    ImmutablePublicationPackage,
    PublicationArtifact,
    PublicationManifest,
)


def _sha(character: str) -> str:
    return f"sha256:{character * 64}"


def _artifact(
    *,
    ordinal: int = 0,
    logical_name: str = "registry_members.csv",
    content: bytes = b"header\n",
) -> PublicationArtifact:
    return PublicationArtifact(
        ordinal=ordinal,
        logical_name=logical_name,
        media_type="text/csv; charset=utf-8",
        byte_count=len(content),
        sha256=_sha("1"),
        content=content,
    )


def _manifest(
    artifacts: tuple[PublicationArtifact, ...] | None = None,
) -> PublicationManifest:
    selected = artifacts or (_artifact(),)
    return PublicationManifest(
        publication_package_version=1,
        serialized_publication_contract_version=1,
        publication_schema_version=1,
        publication_identity_contract_version=1,
        manifest_identity_contract_version=1,
        manifest_identity=_sha("2"),
        publication_aggregate_identity=_sha("3"),
        source_reconciled_registry_identity=_sha("4"),
        artifact_count=len(selected),
        artifacts=selected,
    )


def test_package_domain_is_immutable_and_tuple_based() -> None:
    artifact = _artifact()
    manifest = _manifest()
    package = ImmutablePublicationPackage(
        artifacts=(artifact,),
        manifest=manifest,
        manifest_json=b"{}\n",
    )

    assert isinstance(package.artifacts, tuple)
    assert isinstance(manifest.artifacts, tuple)
    with pytest.raises(FrozenInstanceError):
        artifact.byte_count = 0  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        manifest.artifact_count = 0  # type: ignore[misc]
    with pytest.raises(FrozenInstanceError):
        package.manifest_json = b""  # type: ignore[misc]


def test_artifact_validates_content_size_and_identity_shape() -> None:
    with pytest.raises(ValueError, match="byte_count"):
        replace(_artifact(), byte_count=999)
    with pytest.raises(ValueError, match="sha256"):
        replace(_artifact(), sha256="bad")
    with pytest.raises(ValueError, match="empty"):
        replace(_artifact(), content=b"", byte_count=0)


def test_manifest_rejects_duplicate_or_noncontiguous_inventory() -> None:
    artifact = _artifact()
    with pytest.raises(ValueError, match="duplicate"):
        _manifest((artifact, artifact))
    with pytest.raises(ValueError, match="contiguous"):
        _manifest((replace(artifact, ordinal=1),))


def test_package_requires_exact_manifest_inventory() -> None:
    artifact = _artifact()
    manifest = _manifest()
    with pytest.raises(ValueError, match="inventory"):
        ImmutablePublicationPackage(
            artifacts=(
                replace(
                    artifact,
                    logical_name="other.csv",
                ),
            ),
            manifest=manifest,
            manifest_json=b"{}\n",
        )
