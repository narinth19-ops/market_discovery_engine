import importlib


MODULE = (
    "src.research.reporting.confirmation_execution_identity"
)


def test_confirmation_execution_identity_module_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "compute_confirmation_execution_identity",
    )


def test_confirmation_execution_identity_is_deterministic() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_execution_identity(
        candidate_manifest_identity=(
            "sha256:"
            + "1" * 64
        ),
        execution_contract_identity=(
            "sha256:"
            + "2" * 64
        ),
    )

    second = module.compute_confirmation_execution_identity(
        candidate_manifest_identity=(
            "sha256:"
            + "1" * 64
        ),
        execution_contract_identity=(
            "sha256:"
            + "2" * 64
        ),
    )

    assert first == second


def test_confirmation_execution_identity_changes_when_input_changes() -> None:
    module = importlib.import_module(MODULE)

    first = module.compute_confirmation_execution_identity(
        candidate_manifest_identity=(
            "sha256:"
            + "1" * 64
        ),
        execution_contract_identity=(
            "sha256:"
            + "2" * 64
        ),
    )

    changed = module.compute_confirmation_execution_identity(
        candidate_manifest_identity=(
            "sha256:"
            + "3" * 64
        ),
        execution_contract_identity=(
            "sha256:"
            + "2" * 64
        ),
    )

    assert first != changed


def test_confirmation_execution_identity_rejects_invalid_identity() -> None:
    module = importlib.import_module(MODULE)

    import pytest

    with pytest.raises(ValueError):
        module.compute_confirmation_execution_identity(
            candidate_manifest_identity="invalid",
            execution_contract_identity=(
                "sha256:" + "2" * 64
            ),
        )
