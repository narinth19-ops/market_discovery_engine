import importlib
import pytest


MODULE = (
    "src.research.reporting.confirmation_execution_boundary_verifier"
)


def test_confirmation_execution_boundary_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_execution_boundary",
    )


def test_confirmation_execution_boundary_verifier_accepts_valid_identity() -> None:
    boundary_module = importlib.import_module(
        "src.research.reporting.confirmation_execution_boundary"
    )

    verifier_module = importlib.import_module(MODULE)

    boundary = (
        boundary_module.ConfirmationExecutionBoundary(
            candidate_manifest_identity="sha256:" + "1" * 64,
            execution_contract_identity="sha256:" + "2" * 64,
            future_input_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    verifier_module.verify_confirmation_execution_boundary(
        boundary
    )


def test_confirmation_execution_boundary_verifier_rejects_identity_mutation() -> None:
    boundary_module = importlib.import_module(
        "src.research.reporting.confirmation_execution_boundary"
    )

    verifier_module = importlib.import_module(MODULE)

    boundary = (
        boundary_module.ConfirmationExecutionBoundary(
            candidate_manifest_identity="sha256:" + "1" * 64,
            execution_contract_identity="sha256:" + "2" * 64,
            future_input_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    object.__setattr__(
        boundary,
        "boundary_identity",
        "sha256:" + "9" * 64,
    )

    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_execution_boundary(
            boundary
        )


def test_confirmation_execution_boundary_verifier_rejects_invalid_input_identity() -> None:
    boundary_module = importlib.import_module(
        "src.research.reporting.confirmation_execution_boundary"
    )

    verifier_module = importlib.import_module(MODULE)

    boundary = (
        boundary_module.ConfirmationExecutionBoundary(
            candidate_manifest_identity="sha256:" + "1" * 64,
            execution_contract_identity="sha256:" + "2" * 64,
            future_input_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    object.__setattr__(
        boundary,
        "candidate_manifest_identity",
        "invalid",
    )

    with pytest.raises(ValueError):
        verifier_module.verify_confirmation_execution_boundary(
            boundary
        )
