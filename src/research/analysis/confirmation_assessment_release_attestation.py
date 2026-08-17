from __future__ import annotations

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_ASSESSMENT_RELEASE_ATTESTATION_IDENTITY_CONTRACT_VERSION = 1


def compute_confirmation_assessment_release_attestation_identity(
    *,
    release_identity: str,
    aggregate_attestation_identity: str,
) -> str:
    return compute_research_run_id(
        {
            "confirmation_assessment_release_attestation_identity_contract_version": (
                CONFIRMATION_ASSESSMENT_RELEASE_ATTESTATION_IDENTITY_CONTRACT_VERSION
            ),
            "release_identity": release_identity,
            "aggregate_attestation_identity": (
                aggregate_attestation_identity
            ),
        }
    )
