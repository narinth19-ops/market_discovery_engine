from __future__ import annotations

from src.research.reporting.confirmation_assessment_release_publication_authority import (
    ConfirmationAssessmentReleasePublicationAuthority,
)


def build_confirmation_assessment_release_publication_authority(
    *,
    release_chain_identity: str,
    assessment_release_chain_identity: str,
) -> ConfirmationAssessmentReleasePublicationAuthority:
    if not isinstance(
        release_chain_identity,
        str,
    ):
        raise TypeError(
            "release_chain_identity must be str"
        )

    if not isinstance(
        assessment_release_chain_identity,
        str,
    ):
        raise TypeError(
            "assessment_release_chain_identity must be str"
        )

    return ConfirmationAssessmentReleasePublicationAuthority(
        release_chain_identity=(
            release_chain_identity
        ),
        assessment_release_chain_identity=(
            assessment_release_chain_identity
        ),
    )
