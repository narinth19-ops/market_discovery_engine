import importlib
import pytest

from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)

from src.research.reporting.confirmation_publication_artifact_identity import (
    ConfirmationPublicationArtifactIdentity,
)


MODULE = (
    "src.research.reporting.confirmation_publication_artifact_bridge_verifier"
)


def _artifact_identity() -> ConfirmationPublicationArtifactIdentity:
    return ConfirmationPublicationArtifactIdentity(
        artifacts={
            "artifact.json": b"artifact",
        }
    )


def test_confirmation_publication_artifact_bridge_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_publication_artifact_bridge_identity",
    )


def test_confirmation_publication_artifact_bridge_verifier_accepts_valid_identity() -> None:
    verifier_module = importlib.import_module(MODULE)

    bridge_module = importlib.import_module(
        "src.research.reporting.confirmation_publication_artifact_bridge"
    )

    bridge = bridge_module.ConfirmationPublicationArtifactBridge(
        release_package=ConfirmationReleasePackage(
            release_execution_bridge_identity="sha256:" + "6" * 64,
            release_identity="sha256:" + "3" * 64,
            release_attestation_identity="sha256:" + "7" * 64,
            publication_identity="sha256:" + "2" * 64,
            result_identity="sha256:" + "4" * 64,
        ),
        publication_chain_identity="sha256:" + "1" * 64,
        artifact_identity=_artifact_identity(),
    )

    verifier_module.verify_confirmation_publication_artifact_bridge_identity(
        bridge_identity=bridge.bridge_identity,
        publication_chain_identity=(
            bridge.publication_chain_identity
        ),
        publication_identity=(
            bridge.publication_identity
        ),
        release_identity=(
            bridge.release_identity
        ),
        result_identity=(
            bridge.result_identity
        ),
        artifact_identity=(
            bridge.artifact_identity
        ),
    )


def test_confirmation_publication_artifact_bridge_verifier_rejects_identity_mutation() -> None:
    verifier_module = importlib.import_module(MODULE)

    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_publication_artifact_bridge_identity(
            bridge_identity="sha256:" + "9" * 64,
            publication_chain_identity="sha256:" + "1" * 64,
            publication_identity="sha256:" + "2" * 64,
            release_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
            artifact_identity=_artifact_identity(),
        )
