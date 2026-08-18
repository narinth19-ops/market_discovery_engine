from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_chain import (
    ConfirmationAssessmentReleasePublicationChain,
)


def build_confirmation_assessment_release_publication_chain(
    *,
    assessment_release_chain_identity: str,
    publication_identity: str,
    release_attestation_identity: str,
    result_identity: str,
) -> ConfirmationAssessmentReleasePublicationChain:
    return ConfirmationAssessmentReleasePublicationChain(
        assessment_release_chain_identity=(
            assessment_release_chain_identity
        ),
        publication_identity=publication_identity,
        release_attestation_identity=(
            release_attestation_identity
        ),
        result_identity=result_identity,
    )
