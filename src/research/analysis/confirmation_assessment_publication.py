from __future__ import annotations

from src.research.provenance.canonical import compute_research_run_id


CONFIRMATION_ASSESSMENT_PUBLICATION_IDENTITY_CONTRACT_VERSION = 1


def compute_confirmation_assessment_publication_identity(
    *,
    assessment_attestation_identity: str,
    assessment_registry_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_assessment_publication_identity_contract_version": (
                CONFIRMATION_ASSESSMENT_PUBLICATION_IDENTITY_CONTRACT_VERSION
            ),
            "assessment_attestation_identity": (
                assessment_attestation_identity
            ),
            "assessment_registry_identity": (
                assessment_registry_identity
            ),
        }
    )
