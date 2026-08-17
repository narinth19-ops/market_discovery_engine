from __future__ import annotations

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_EXECUTION_IDENTITY_CONTRACT_VERSION = 1


def compute_confirmation_execution_identity(
    *,
    candidate_manifest_identity: str,
    execution_contract_identity: str,
    identity_contract_version: int = (
        CONFIRMATION_EXECUTION_IDENTITY_CONTRACT_VERSION
    ),
) -> str:
    return compute_research_run_id(
        {
            "identity_contract_version": (
                identity_contract_version
            ),
            "candidate_manifest_identity": (
                candidate_manifest_identity
            ),
            "execution_contract_identity": (
                execution_contract_identity
            ),
        }
    )
