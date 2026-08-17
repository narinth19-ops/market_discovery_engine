from __future__ import annotations

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_FUTURE_INPUT_IDENTITY_CONTRACT_VERSION = 1


def compute_confirmation_future_input_identity(
    *,
    future_manifest_identity: str,
    source_identity: str,
    identity_contract_version: int = (
        CONFIRMATION_FUTURE_INPUT_IDENTITY_CONTRACT_VERSION
    ),
) -> str:
    return compute_research_run_id(
        {
            "identity_contract_version": (
                identity_contract_version
            ),
            "future_manifest_identity": (
                future_manifest_identity
            ),
            "source_identity": (
                source_identity
            ),
        }
    )
