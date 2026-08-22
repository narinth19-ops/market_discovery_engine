import importlib
import pytest


def _release_package():
    module = importlib.import_module(
        "src.research.reporting.confirmation_release_package"
    )

    return module.ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "1" * 64,
        release_identity="sha256:" + "2" * 64,
        release_attestation_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )


def _artifact_identity():
    module = importlib.import_module(
        "src.research.reporting.confirmation_publication_artifact_identity"
    )

    return module.ConfirmationPublicationArtifactIdentity(
        artifacts={
            "report.json": b"alpha",
        }
    )


def test_artifact_bridge_requires_artifact_identity_carrier():
    bridge_module = importlib.import_module(
        "src.research.reporting.confirmation_publication_artifact_bridge"
    )

    with pytest.raises(TypeError):
        bridge_module.ConfirmationPublicationArtifactBridge(
            release_package=_release_package(),
            publication_chain_identity="sha256:" + "6" * 64,
            artifact_identity="sha256:" + "7" * 64,
        )


def test_artifact_bridge_accepts_artifact_identity_carrier():
    bridge_module = importlib.import_module(
        "src.research.reporting.confirmation_publication_artifact_bridge"
    )

    bridge = bridge_module.ConfirmationPublicationArtifactBridge(
        release_package=_release_package(),
        publication_chain_identity="sha256:" + "6" * 64,
        artifact_identity=_artifact_identity(),
    )

    assert (
        bridge.artifact_identity
        == bridge.artifact_identity_carrier.artifact_identity
    )
