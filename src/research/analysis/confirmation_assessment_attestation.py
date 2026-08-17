from __future__ import annotations

from src.research.provenance.canonical import compute_research_run_id


CONFIRMATION_ASSESSMENT_ATTESTATION_IDENTITY_CONTRACT_VERSION = 1


def compute_confirmation_assessment_attestation_identity(
    *,
    registry_identity: str,
    execution_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_assessment_attestation_identity_contract_version": (
                CONFIRMATION_ASSESSMENT_ATTESTATION_IDENTITY_CONTRACT_VERSION
            ),
            "registry_identity": registry_identity,
            "execution_identity": execution_identity,
        }
    )
