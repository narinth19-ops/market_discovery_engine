import importlib
import pytest


MODULE = (
    "src.research.reporting.confirmation_release_chain"
)


def test_confirmation_release_chain_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationReleaseChain",
    )


def test_confirmation_release_chain_binds_release_inputs() -> None:
    module = importlib.import_module(MODULE)

    chain = module.ConfirmationReleaseChain(
        execution_package_identity="sha256:" + "1" * 64,
        execution_release_bridge_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        release_attestation_identity="sha256:" + "4" * 64,
        publication_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    assert chain.execution_package_identity == (
        "sha256:" + "1" * 64
    )

    assert chain.execution_release_bridge_identity == (
        "sha256:" + "2" * 64
    )

    assert chain.release_identity == (
        "sha256:" + "3" * 64
    )

    assert chain.release_attestation_identity == (
        "sha256:" + "4" * 64
    )

    assert chain.publication_identity == (
        "sha256:" + "5" * 64
    )

    assert chain.result_identity == (
        "sha256:" + "6" * 64
    )


def test_confirmation_release_chain_identity_changes_when_execution_package_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationReleaseChain(
        execution_package_identity="sha256:" + "1" * 64,
        execution_release_bridge_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        release_attestation_identity="sha256:" + "4" * 64,
        publication_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    changed = module.ConfirmationReleaseChain(
        execution_package_identity="sha256:" + "9" * 64,
        execution_release_bridge_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        release_attestation_identity="sha256:" + "4" * 64,
        publication_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    assert first.release_chain_identity != (
        changed.release_chain_identity
    )


def test_confirmation_release_chain_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationReleaseChain(
        execution_package_identity="sha256:" + "1" * 64,
        execution_release_bridge_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        release_attestation_identity="sha256:" + "4" * 64,
        publication_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    second = module.ConfirmationReleaseChain(
        execution_package_identity="sha256:" + "1" * 64,
        execution_release_bridge_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        release_attestation_identity="sha256:" + "4" * 64,
        publication_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    assert first.release_chain_identity == (
        second.release_chain_identity
    )


def test_confirmation_release_chain_rejects_invalid_identity() -> None:
    module = importlib.import_module(MODULE)

    with pytest.raises(ValueError):
        module.ConfirmationReleaseChain(
            execution_package_identity="invalid",
            execution_release_bridge_identity="sha256:" + "2" * 64,
            release_identity="sha256:" + "3" * 64,
            release_attestation_identity="sha256:" + "4" * 64,
            publication_identity="sha256:" + "5" * 64,
            result_identity="sha256:" + "6" * 64,
        )
