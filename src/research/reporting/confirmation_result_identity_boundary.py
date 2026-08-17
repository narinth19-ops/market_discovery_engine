from __future__ import annotations

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_RESULT_IDENTITY_CONTRACT_VERSION = 1


def compute_confirmation_result_identity(
    *,
    confirmation_execution_identity: str,
    future_input_identity: str,
    identity_contract_version: int = (
        CONFIRMATION_RESULT_IDENTITY_CONTRACT_VERSION
    ),
) -> str:
    return compute_research_run_id(
        {
            "identity_contract_version": (
                identity_contract_version
            ),
            "confirmation_execution_identity": (
                confirmation_execution_identity
            ),
            "future_input_identity": (
                future_input_identity
            ),
        }
    )
