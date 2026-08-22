from __future__ import annotations

import pytest

from src.research.reporting.confirmation_publication_artifact_bridge import (
    ConfirmationPublicationArtifactBridge,
)
from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)

from src.research.reporting.confirmation_publication_artifact_identity import (
ConfirmationPublicationArtifactIdentity,
)


def _package() -> ConfirmationReleasePackage:
    return ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "1" * 64,
        release_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )


def _artifact_identity(
    payload: bytes = b"artifact",
) -> ConfirmationPublicationArtifactIdentity:
    return ConfirmationPublicationArtifactIdentity(
        artifacts={
            "artifact.json": payload,
        }
    )


def _bridge(
    package: ConfirmationReleasePackage,
    *,
    artifact_identity: ConfirmationPublicationArtifactIdentity | None = None,
) -> ConfirmationPublicationArtifactBridge:
    return ConfirmationPublicationArtifactBridge(
        release_package=package,
        publication_chain_identity="sha256:" + "7" * 64,
        artifact_identity=(
            artifact_identity
            if artifact_identity is not None
            else _artifact_identity()
        ),
    )

def test_artifact_bridge_derives_release_lineage_from_canonical_package() -> None:
    package = _package()
    bridge = _bridge(package)

    assert bridge.release_identity == package.release_identity
    assert bridge.publication_identity == package.publication_identity
    assert bridge.result_identity == package.result_identity
    assert bridge.artifact_identity == _artifact_identity().artifact_identity


def test_artifact_bridge_identity_changes_with_materialized_artifact() -> None:
    package = _package()
    first = _bridge(
        package,
        artifact_identity=_artifact_identity(b"first"),
    )
    changed = _bridge(
        package,
        artifact_identity=_artifact_identity(b"changed"),
    )

    assert first.bridge_identity != changed.bridge_identity


@pytest.mark.parametrize(
    "field_name",
    (
        "package_identity",
        "release_execution_bridge_identity",
        "release_identity",
        "release_attestation_identity",
        "publication_identity",
        "result_identity",
    ),
)
def test_artifact_bridge_rejects_mutated_release_package_lineage(
    field_name: str,
) -> None:
    package = _package()
    object.__setattr__(
        package,
        field_name,
        "sha256:" + "9" * 64,
    )

    with pytest.raises(ValueError, match="package identity"):
        _bridge(package)


def test_artifact_bridge_rejects_loose_identity_construction() -> None:
    with pytest.raises(TypeError):
        ConfirmationPublicationArtifactBridge(
            publication_chain_identity="sha256:" + "7" * 64,
            artifact_identity=_artifact_identity(b"first"),
        )
