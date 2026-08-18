from __future__ import annotations

from src.research.reporting.confirmation_execution_contract import (
    ConfirmationExecutionContract,
)


def compute_confirmation_execution_contract_identity(
    contract: ConfirmationExecutionContract,
) -> str:
    return contract.contract_identity
