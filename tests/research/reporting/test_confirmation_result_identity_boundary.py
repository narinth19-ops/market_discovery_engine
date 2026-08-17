import importlib


MODULE = (
    "src.research.reporting.confirmation_result_identity_boundary"
)


def test_confirmation_result_identity_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "compute_confirmation_result_identity",
    )


def test_confirmation_result_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_result_identity(
        confirmation_execution_identity=(
            "sha256:" + "1" * 64
        ),
        future_input_identity=(
            "sha256:" + "2" * 64
        ),
    )

    second = module.compute_confirmation_result_identity(
        confirmation_execution_identity=(
            "sha256:" + "1" * 64
        ),
        future_input_identity=(
            "sha256:" + "2" * 64
        ),
    )

    assert first == second


def test_confirmation_result_identity_changes_when_execution_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_result_identity(
        confirmation_execution_identity=(
            "sha256:" + "1" * 64
        ),
        future_input_identity=(
            "sha256:" + "2" * 64
        ),
    )

    changed = module.compute_confirmation_result_identity(
        confirmation_execution_identity=(
            "sha256:" + "3" * 64
        ),
        future_input_identity=(
            "sha256:" + "2" * 64
        ),
    )

    assert first != changed
