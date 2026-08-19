from __future__ import annotations

from src.research.reporting.confirmation_execution_contract import (
    ConfirmationExecutionContract,
)
from src.research.reporting.confirmation_execution_contract_identity import (
    compute_confirmation_execution_contract_identity,
)


def _contract() -> ConfirmationExecutionContract:
    return ConfirmationExecutionContract(
        manifest_identity="sha256:" + "1" * 64,
    )


def test_confirmation_execution_contract_identity_is_deterministic():
    contract = _contract()

    first = compute_confirmation_execution_contract_identity(contract)
    second = compute_confirmation_execution_contract_identity(contract)

    assert first == second
    assert first.startswith("sha256:")


def test_confirmation_execution_contract_identity_matches_contract_identity():
    contract = _contract()

    identity = compute_confirmation_execution_contract_identity(contract)

    assert identity == contract.contract_identity


def test_confirmation_execution_contract_identity_rejects_invalid_identity() -> None:
    import pytest

    class InvalidContract:
        contract_identity = "invalid"

    with pytest.raises(ValueError):
        compute_confirmation_execution_contract_identity(
            InvalidContract()
        )
