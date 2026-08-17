import importlib


MODULE = (
    "src.research.reporting.confirmation_execution_boundary"
)


def test_confirmation_execution_boundary_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationExecutionBoundary",
    )


def test_confirmation_execution_boundary_binds_execution_inputs() -> None:
    module = importlib.import_module(MODULE)

    boundary = module.ConfirmationExecutionBoundary(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        future_input_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    assert boundary.candidate_manifest_identity == (
        "sha256:" + "1" * 64
    )

    assert boundary.execution_contract_identity == (
        "sha256:" + "2" * 64
    )

    assert boundary.future_input_identity == (
        "sha256:" + "3" * 64
    )

    assert boundary.result_identity == (
        "sha256:" + "4" * 64
    )


def test_confirmation_execution_boundary_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationExecutionBoundary(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        future_input_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    second = module.ConfirmationExecutionBoundary(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        future_input_identity="sha256:" + "3" * 64,
        result_identity="sha256:" + "4" * 64,
    )

    assert first.boundary_identity == (
        second.boundary_identity
    )
