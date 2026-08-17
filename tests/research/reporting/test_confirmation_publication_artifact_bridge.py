import importlib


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
        publication_chain_identity="sha256:" + "1" * 64,
        publication_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
        artifact_identity="sha256:" + "5" * 64,
    )

    assert bridge.publication_chain_identity == (
        "sha256:" + "1" * 64
    )

    assert bridge.publication_identity == (
        "sha256:" + "2" * 64
    )

    assert bridge.release_identity == (
        "sha256:" + "3" * 64
    )

    assert bridge.result_identity == (
        "sha256:" + "4" * 64
    )

    assert bridge.artifact_identity == (
        "sha256:" + "5" * 64
    )


def test_confirmation_publication_artifact_bridge_identity_changes_when_publication_chain_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationPublicationArtifactBridge(
        publication_chain_identity="sha256:" + "1" * 64,
        publication_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
        artifact_identity="sha256:" + "5" * 64,
    )

    changed = module.ConfirmationPublicationArtifactBridge(
        publication_chain_identity="sha256:" + "9" * 64,
        publication_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
        artifact_identity="sha256:" + "5" * 64,
    )

    assert (
        first.bridge_identity
        != changed.bridge_identity
    )


def test_confirmation_publication_artifact_bridge_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationPublicationArtifactBridge(
        publication_chain_identity="sha256:" + "1" * 64,
        publication_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
        artifact_identity="sha256:" + "5" * 64,
    )

    second = module.ConfirmationPublicationArtifactBridge(
        publication_chain_identity="sha256:" + "1" * 64,
        publication_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
        artifact_identity="sha256:" + "5" * 64,
    )

    assert (
        first.bridge_identity
        == second.bridge_identity
    )
