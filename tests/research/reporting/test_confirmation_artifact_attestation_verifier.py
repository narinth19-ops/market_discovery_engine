import importlib
import pytest


MODULE = (
    "src.research.reporting.confirmation_artifact_attestation_verifier"
)


def test_confirmation_artifact_attestation_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_artifact_attestation_identity",
    )


def test_confirmation_artifact_attestation_verifier_accepts_valid_identity() -> None:
    verifier_module = importlib.import_module(MODULE)

    attestation_module = importlib.import_module(
        "src.research.reporting.confirmation_artifact_attestation"
    )

    attestation = attestation_module.ConfirmationArtifactAttestation(
        artifact_identity="sha256:" + "1" * 64,
        publication_artifact_bridge_identity="sha256:" + "2" * 64,
        publication_chain_identity="sha256:" + "3" * 64,
        release_identity="sha256:" + "4" * 64,
        result_identity="sha256:" + "5" * 64,
    )

    verifier_module.verify_confirmation_artifact_attestation_identity(
        attestation_identity=(
            attestation.attestation_identity
        ),
        artifact_identity=(
            attestation.artifact_identity
        ),
        publication_artifact_bridge_identity=(
            attestation.publication_artifact_bridge_identity
        ),
        publication_chain_identity=(
            attestation.publication_chain_identity
        ),
        release_identity=(
            attestation.release_identity
        ),
        result_identity=(
            attestation.result_identity
        ),
    )


def test_confirmation_artifact_attestation_verifier_rejects_identity_mutation() -> None:
    verifier_module = importlib.import_module(MODULE)

    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_artifact_attestation_identity(
            attestation_identity="sha256:" + "9" * 64,
            artifact_identity="sha256:" + "1" * 64,
            publication_artifact_bridge_identity="sha256:" + "2" * 64,
            publication_chain_identity="sha256:" + "3" * 64,
            release_identity="sha256:" + "4" * 64,
            result_identity="sha256:" + "5" * 64,
        )
