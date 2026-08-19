from __future__ import annotations

from src.research.reporting.confirmation_execution_contract import (
    ConfirmationExecutionContract,
)



def _require_sha256(
    value: str,
    field_name: str,
) -> None:
    if not isinstance(value, str):
        raise ValueError(
            f"{field_name} must be sha256 identity"
        )

    digest = value.removeprefix("sha256:")

    if (
        not value.startswith("sha256:")
        or len(digest) != 64
        or any(
            character not in "0123456789abcdef"
            for character in digest
        )
    ):
        raise ValueError(
            f"{field_name} must be sha256:<64 lowercase hex>"
        )


def compute_confirmation_execution_contract_identity(
    contract: ConfirmationExecutionContract,
) -> str:
    _require_sha256(
        contract.contract_identity,
        "contract_identity",
    )

    return contract.contract_identity
