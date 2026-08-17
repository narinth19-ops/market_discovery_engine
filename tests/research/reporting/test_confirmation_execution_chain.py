import importlib


def test_confirmation_execution_chain_topology() -> None:
    boundary_module = importlib.import_module(
        "src.research.reporting.confirmation_execution_boundary"
    )

    identity_module = importlib.import_module(
        "src.research.reporting.confirmation_execution_identity"
    )

    boundary_one = (
        boundary_module.ConfirmationExecutionBoundary(
            candidate_manifest_identity="sha256:" + "1" * 64,
            execution_contract_identity="sha256:" + "2" * 64,
            future_input_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    execution_identity_one = (
        identity_module.compute_confirmation_execution_identity(
            candidate_manifest_identity=(
                "sha256:" + "1" * 64
            ),
            execution_contract_identity=(
                "sha256:" + "2" * 64
            ),
        )
    )

    boundary_two = (
        boundary_module.ConfirmationExecutionBoundary(
            candidate_manifest_identity="sha256:" + "9" * 64,
            execution_contract_identity="sha256:" + "2" * 64,
            future_input_identity="sha256:" + "3" * 64,
            result_identity="sha256:" + "4" * 64,
        )
    )

    execution_identity_two = (
        identity_module.compute_confirmation_execution_identity(
            candidate_manifest_identity=(
                "sha256:" + "9" * 64
            ),
            execution_contract_identity=(
                "sha256:" + "2" * 64
            ),
        )
    )

    assert execution_identity_one != execution_identity_two

    assert (
        boundary_one.boundary_identity
        != boundary_two.boundary_identity
    )


def test_confirmation_execution_chain_preserves_downstream_bindings() -> None:
    module = importlib.import_module(
        "src.research.reporting.confirmation_execution_boundary"
    )

    boundary = module.ConfirmationExecutionBoundary(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        future_input_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    assert boundary.future_input_identity == (
        "sha256:" + "3" * 64
    )

    assert boundary.result_identity == (
        "sha256:" + "4" * 64
    )
