import importlib
import pytest


MODULE = (
    "src.research.reporting.confirmation_release_chain_verifier"
)


def test_confirmation_release_chain_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_release_chain_identity",
    )


def test_confirmation_release_chain_verifier_accepts_valid_identity() -> None:
    verifier_module = importlib.import_module(MODULE)

    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_release_chain"
    )

    chain = identity_module.ConfirmationReleaseChain(
        execution_package_identity="sha256:" + "1" * 64,
        execution_release_bridge_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        release_attestation_identity="sha256:" + "4" * 64,
        publication_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    verifier_module.verify_confirmation_release_chain_identity(
        release_chain_identity=(
            chain.release_chain_identity
        ),
        execution_package_identity=(
            chain.execution_package_identity
        ),
        execution_release_bridge_identity=(
            chain.execution_release_bridge_identity
        ),
        release_identity=chain.release_identity,
        release_attestation_identity=(
            chain.release_attestation_identity
        ),
        publication_identity=(
            chain.publication_identity
        ),
        result_identity=chain.result_identity,
    )


def test_confirmation_release_chain_verifier_rejects_identity_mutation() -> None:
    verifier_module = importlib.import_module(MODULE)

    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_release_chain"
    )

    chain = identity_module.ConfirmationReleaseChain(
        execution_package_identity="sha256:" + "1" * 64,
        execution_release_bridge_identity="sha256:" + "2" * 64,
        release_identity="sha256:" + "3" * 64,
        release_attestation_identity="sha256:" + "4" * 64,
        publication_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_release_chain_identity(
            release_chain_identity=(
                "sha256:" + "9" * 64
            ),
            execution_package_identity=(
                chain.execution_package_identity
            ),
            execution_release_bridge_identity=(
                chain.execution_release_bridge_identity
            ),
            release_identity=chain.release_identity,
            release_attestation_identity=(
                chain.release_attestation_identity
            ),
            publication_identity=(
                chain.publication_identity
            ),
            result_identity=chain.result_identity,
        )
