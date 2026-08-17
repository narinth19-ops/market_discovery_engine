import importlib
import pytest


MODULE = (
    "src.research.reporting.confirmation_publication_bridge_verifier"
)


def test_confirmation_publication_bridge_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_publication_bridge_identity",
    )


def test_confirmation_publication_bridge_verifier_accepts_valid_identity() -> None:
    verifier_module = importlib.import_module(MODULE)

    bridge_module = importlib.import_module(
        "src.research.reporting.confirmation_publication_bridge"
    )

    bridge = bridge_module.ConfirmationPublicationBridge(
        release_package_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    verifier_module.verify_confirmation_publication_bridge_identity(
        bridge_identity=bridge.bridge_identity,
        release_package_identity=(
            bridge.release_package_identity
        ),
        release_chain_identity=(
            bridge.release_chain_identity
        ),
        release_identity=bridge.release_identity,
        publication_identity=(
            bridge.publication_identity
        ),
        result_identity=bridge.result_identity,
    )


def test_confirmation_publication_bridge_verifier_rejects_identity_mutation() -> None:
    verifier_module = importlib.import_module(MODULE)

    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_publication_bridge_identity(
            bridge_identity="sha256:" + "9" * 64,
            release_package_identity="sha256:" + "1" * 64,
            release_chain_identity="sha256:" + "2" * 64,
            release_identity="sha256:" + "3" * 64,
            publication_identity="sha256:" + "4" * 64,
            result_identity="sha256:" + "5" * 64,
        )
