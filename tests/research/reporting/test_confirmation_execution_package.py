import importlib


MODULE = (
    "src.research.reporting.confirmation_execution_package"
)


def test_confirmation_execution_package_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "ConfirmationExecutionPackage",
    )


def test_confirmation_execution_package_binds_execution_inputs() -> None:
    module = importlib.import_module(MODULE)

    package = module.ConfirmationExecutionPackage(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        execution_identity="sha256:" + "3" * 64,
        future_input_identity="sha256:" + "4" * 64,
        execution_boundary_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    assert package.candidate_manifest_identity == (
        "sha256:" + "1" * 64
    )

    assert package.execution_contract_identity == (
        "sha256:" + "2" * 64
    )

    assert package.execution_identity == (
        "sha256:" + "3" * 64
    )

    assert package.future_input_identity == (
        "sha256:" + "4" * 64
    )

    assert package.execution_boundary_identity == (
        "sha256:" + "5" * 64
    )

    assert package.result_identity == (
        "sha256:" + "6" * 64
    )


def test_confirmation_execution_package_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.ConfirmationExecutionPackage(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        execution_identity="sha256:" + "3" * 64,
        future_input_identity="sha256:" + "4" * 64,
        execution_boundary_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    second = module.ConfirmationExecutionPackage(
        candidate_manifest_identity="sha256:" + "1" * 64,
        execution_contract_identity="sha256:" + "2" * 64,
        execution_identity="sha256:" + "3" * 64,
        future_input_identity="sha256:" + "4" * 64,
        execution_boundary_identity="sha256:" + "5" * 64,
        result_identity="sha256:" + "6" * 64,
    )

    assert first.package_identity == (
        second.package_identity
    )
