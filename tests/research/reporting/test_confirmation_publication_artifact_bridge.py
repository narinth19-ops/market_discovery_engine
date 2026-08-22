import importlib

from src.research.reporting.confirmation_release_package import (
    ConfirmationReleasePackage,
)


def _release_package() -> ConfirmationReleasePackage:
    return ConfirmationReleasePackage(
        release_execution_bridge_identity="sha256:" + "6" * 64,
        release_identity="sha256:" + "3" * 64,
        release_attestation_identity="sha256:" + "7" * 64,
        publication_identity="sha256:" + "2" * 64,
        result_identity="sha256:" + "4" * 64,
    )


MODULE = (
    "src.research.reporting.confirmation_publication_artifact_bridge"
)


def test_confirmation_publication_artifact_bridge_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationPublicationArtifactBridge",
    )


def test_confirmation_publication_artifact_bridge_binds_artifact_inputs() -> None:
    module = importlib.import_module(MODULE)

    bridge = module.ConfirmationPublicationArtifactBridge(
        release_package=_release_package(),
        publication_chain_identity="sha256:" + "1" * 64,
        artifact_identity="sha256:" + "5" * 64,
    )

    assert bridge.publication_chain_identity == (
        "sha256:" + "1" * 64
    )

    assert bridge.publication_identity == (
        bridge.release_package.publication_identity
    )

    assert bridge.release_identity == (
        bridge.release_package.release_identity
    )

    assert bridge.result_identity == (
        bridge.release_package.result_identity
    )

    assert bridge.artifact_identity == (
        "sha256:" + "5" * 64
    )


def test_confirmation_publication_artifact_bridge_identity_changes_when_publication_chain_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationPublicationArtifactBridge(
        release_package=_release_package(),
        publication_chain_identity="sha256:" + "1" * 64,
        artifact_identity="sha256:" + "5" * 64,
    )

    changed = module.ConfirmationPublicationArtifactBridge(
        release_package=_release_package(),
        publication_chain_identity="sha256:" + "9" * 64,
        artifact_identity="sha256:" + "5" * 64,
    )

    assert (
        first.bridge_identity
        != changed.bridge_identity
    )


def test_confirmation_publication_artifact_bridge_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationPublicationArtifactBridge(
        release_package=_release_package(),
        publication_chain_identity="sha256:" + "1" * 64,
        artifact_identity="sha256:" + "5" * 64,
    )

    second = module.ConfirmationPublicationArtifactBridge(
        release_package=_release_package(),
        publication_chain_identity="sha256:" + "1" * 64,
        artifact_identity="sha256:" + "5" * 64,
    )

    assert (
        first.bridge_identity
        == second.bridge_identity
    )
