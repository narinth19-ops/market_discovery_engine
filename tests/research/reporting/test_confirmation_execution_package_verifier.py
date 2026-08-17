import importlib

import pytest


MODULE = (
    "src.research.reporting.confirmation_execution_package_verifier"
)


def test_confirmation_execution_package_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_execution_package_identity",
    )


def test_confirmation_execution_package_verifier_accepts_valid_identity() -> None:
    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_execution_package"
    )

    verifier_module = importlib.import_module(MODULE)

    package_identity = (
        identity_module.ConfirmationExecutionPackage(
            candidate_manifest_identity="sha256:" + "1" * 64,
            execution_contract_identity="sha256:" + "2" * 64,
            execution_identity="sha256:" + "3" * 64,
            future_input_identity="sha256:" + "4" * 64,
            execution_boundary_identity="sha256:" + "5" * 64,
            result_identity="sha256:" + "6" * 64,
        ).package_identity
    )

    verifier_module.verify_confirmation_execution_package_identity(
        package_identity=package_identity,
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        execution_identity="sha256:" + "3" * 64,
        future_input_identity="sha256:" + "4" * 64,
        execution_boundary_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )


def test_confirmation_execution_package_verifier_rejects_identity_mutation() -> None:
    verifier_module = importlib.import_module(MODULE)

    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_execution_package_identity(
            package_identity="sha256:" + "9" * 64,
            candidate_manifest_identity="sha256:" + "1" * 64,
            execution_contract_identity="sha256:" + "2" * 64,
            execution_identity="sha256:" + "3" * 64,
            future_input_identity="sha256:" + "4" * 64,
            execution_boundary_identity="sha256:" + "5" * 64,
            result_identity="sha256:" + "6" * 64,
        )
