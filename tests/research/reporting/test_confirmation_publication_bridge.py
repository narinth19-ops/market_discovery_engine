import importlib
import pytest


MODULE = (
    "src.research.reporting.confirmation_publication_bridge"
)


def test_confirmation_publication_bridge_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationPublicationBridge",
    )


def test_confirmation_publication_bridge_binds_publication_inputs() -> None:
    module = importlib.import_module(MODULE)

    bridge = module.ConfirmationPublicationBridge(
        release_package_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    assert bridge.release_package_identity == (
        "sha256:" + "1" * 64
    )

    assert bridge.release_chain_identity == (
        "sha256:" + "2" * 64
    )

    assert bridge.release_identity == (
        "sha256:" + "3" * 64
    )

    assert bridge.publication_identity == (
        "sha256:" + "4" * 64
    )

    assert bridge.result_identity == (
        "sha256:" + "5" * 64
    )


def test_confirmation_publication_bridge_identity_changes_when_release_package_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationPublicationBridge(
        release_package_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    changed = module.ConfirmationPublicationBridge(
        release_package_identity="sha256:" + "9" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    assert (
        first.bridge_identity
        != changed.bridge_identity
    )


def test_confirmation_publication_bridge_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationPublicationBridge(
        release_package_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    second = module.ConfirmationPublicationBridge(
        release_package_identity="sha256:" + "1" * 64,
        release_chain_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        publication_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    assert (
        first.bridge_identity
        == second.bridge_identity
    )
