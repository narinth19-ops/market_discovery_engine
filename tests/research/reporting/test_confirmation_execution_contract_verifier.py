import importlib


MODULE = (
    "src.research.reporting."
    "confirmation_execution_contract_verifier"
)


def test_confirmation_execution_contract_verifier_exists() -> None:
    module = importlib.import_module(MODULE)

    assert hasattr(
        module,
        "verify_confirmation_execution_contract",
    )


def test_confirmation_execution_contract_verifier_accepts_valid_contract() -> None:
    module = importlib.import_module(MODULE)

    from src.research.reporting.confirmation_execution_contract import (
        ConfirmationExecutionContract,
    )

    contract = ConfirmationExecutionContract(
        manifest_identity=(
            "sha256:"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        )
    )

    assert (
        module.verify_confirmation_execution_contract(
            contract
        )
        is contract
    )


def test_confirmation_execution_contract_verifier_rejects_identity_mutation() -> None:
    module = importlib.import_module(MODULE)

    from src.research.reporting.confirmation_execution_contract import (
        ConfirmationExecutionContract,
    )

    contract = ConfirmationExecutionContract(
        manifest_identity=(
            "sha256:"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        )
    )

    object.__setattr__(
        contract,
        "contract_identity",
        (
            "sha256:"
            "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
            "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
        ),
    )

    try:
        module.verify_confirmation_execution_contract(
            contract
        )
    except ValueError:
        return

    raise AssertionError(
        "mutated contract identity must be rejected"
    )
