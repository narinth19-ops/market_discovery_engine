from __future__ import annotations

from src.research.reporting.confirmation_execution_contract import (
    ConfirmationExecutionContract,
)


def verify_confirmation_execution_contract(
    value: ConfirmationExecutionContract,
) -> ConfirmationExecutionContract:
    if not isinstance(
        value,
        ConfirmationExecutionContract,
    ):
        raise ValueError(
            "invalid confirmation execution contract"
        )

    expected = ConfirmationExecutionContract(
        manifest_identity=value.manifest_identity
    )

    if (
        value.contract_identity
        != expected.contract_identity
    ):
        raise ValueError(
            "confirmation execution contract identity mismatch"
        )

    return value
