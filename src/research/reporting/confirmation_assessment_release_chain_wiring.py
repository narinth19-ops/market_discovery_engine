from __future__ import annotations

from dataclasses import dataclass

from src.research.provenance.canonical import (
    compute_research_run_id,
)


CONFIRMATION_ASSESSMENT_RELEASE_CHAIN_WIRING_CONTRACT_VERSION = 1


@dataclass(frozen=True)
class ConfirmationAssessmentReleaseChain:
    chain_identity: str
    assessment_release_package_identity: str
    execution_release_bridge_identity: str
    release_attestation_identity: str
    publication_identity: str
    result_identity: str


def build_confirmation_assessment_release_chain(
    *,
    assessment_release_package_identity: str,
    execution_release_bridge_identity: str,
    release_attestation_identity: str,
    publication_identity: str,
    result_identity: str,
) -> ConfirmationAssessmentReleaseChain:

    chain_identity = compute_research_run_id(
        {
            "confirmation_assessment_release_chain_wiring_contract_version": (
                CONFIRMATION_ASSESSMENT_RELEASE_CHAIN_WIRING_CONTRACT_VERSION
            ),
            "assessment_release_package_identity": (
                assessment_release_package_identity
            ),
            "execution_release_bridge_identity": (
                execution_release_bridge_identity
            ),
            "release_attestation_identity": (
                release_attestation_identity
            ),
            "publication_identity": publication_identity,
            "result_identity": result_identity,
        }
    )

    return ConfirmationAssessmentReleaseChain(
        chain_identity=chain_identity,
        assessment_release_package_identity=(
            assessment_release_package_identity
        ),
        execution_release_bridge_identity=(
            execution_release_bridge_identity
        ),
        release_attestation_identity=(
            release_attestation_identity
        ),
        publication_identity=publication_identity,
        result_identity=result_identity,
    )
