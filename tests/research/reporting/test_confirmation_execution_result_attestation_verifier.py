import importlib

import pytest


MODULE = (
    "src.research.reporting.confirmation_execution_result_attestation_verifier"
)


def test_confirmation_execution_result_attestation_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_execution_result_attestation_identity",
    )


def test_confirmation_execution_result_attestation_verifier_accepts_valid_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_execution_result_attestation"
    )

    verifier_module = importlib.import_module(MODULE)

    attestation = (
        identity_module.ConfirmationExecutionResultAttestation(
            execution_result_identity="sha256:" + "1" * 64,
            execution_package_identity="sha256:" + "2" * 64,
            execution_identity="sha256:" + "3" * 64,
        )
    )

    verifier_module.verify_confirmation_execution_result_attestation_identity(
        attestation_identity=(
            attestation.attestation_identity
        ),
        execution_result_identity=(
            attestation.execution_result_identity
        ),
        execution_package_identity=(
            attestation.execution_package_identity
        ),
        execution_identity=(
            attestation.execution_identity
        ),
    )


def test_confirmation_execution_result_attestation_verifier_rejects_identity_mutation() -> None:
    verifier_module = importlib.import_module(MODULE)

    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_execution_result_attestation_identity(
            attestation_identity="sha256:" + "9" * 64,
            execution_result_identity="sha256:" + "1" * 64,
            execution_package_identity="sha256:" + "2" * 64,
            execution_identity="sha256:" + "3" * 64,
        )
