import importlib

import pytest


MODULE = (
    "src.research.reporting.confirmation_execution_result_attestation"
)


def test_confirmation_execution_result_attestation_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationExecutionResultAttestation",
    )


def test_confirmation_execution_result_attestation_binds_runtime_result() -> None:
    module = importlib.import_module(MODULE)

    attestation = module.ConfirmationExecutionResultAttestation(
        execution_result_identity="sha256:" + "1" * 64,
        execution_package_identity="sha256:" + "2" * 64,
        execution_identity="sha256:" + "3" * 64,
    )

    assert attestation.execution_result_identity == (
        "sha256:" + "1" * 64
    )

    assert attestation.execution_package_identity == (
        "sha256:" + "2" * 64
    )

    assert attestation.execution_identity == (
        "sha256:" + "3" * 64
    )


def test_confirmation_execution_result_attestation_identity_changes_when_result_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationExecutionResultAttestation(
        execution_result_identity="sha256:" + "1" * 64,
        execution_package_identity="sha256:" + "2" * 64,
        execution_identity="sha256:" + "3" * 64,
    )

    changed = module.ConfirmationExecutionResultAttestation(
        execution_result_identity="sha256:" + "9" * 64,
        execution_package_identity="sha256:" + "2" * 64,
        execution_identity="sha256:" + "3" * 64,
    )

    assert first.attestation_identity != (
        changed.attestation_identity
    )


def test_confirmation_execution_result_attestation_rejects_invalid_identity() -> None:
    module = importlib.import_module(MODULE)

    with pytest.raises(ValueError):
        module.ConfirmationExecutionResultAttestation(
            execution_result_identity="invalid",
            execution_package_identity="sha256:" + "2" * 64,
            execution_identity="sha256:" + "3" * 64,
        )
